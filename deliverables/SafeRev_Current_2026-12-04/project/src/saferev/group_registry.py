"""Exact frozen v1 assignment and append-only conservative exposure registry.

No semantic reads, balancing, model calls or real-data quota claims occur here.
Version metadata must come from the preregistered structural intake, not labels.
"""

import hashlib
import json
import os
from collections import defaultdict
from collections.abc import Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Literal
from uuid import uuid4

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, model_validator

from saferev.cap_policy import Digest, Text
from saferev.capture_worker import _process_lock
from saferev.registry_snapshot import guard_registry_snapshot

SALT = b"saferev-evaluation-v1|2026-10-12|split-01"
DOMAIN = b"saferev-component-v1\x00"
ZERO = "0" * 64


class Model(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class VersionFields(Model):
    family: Literal["NWS", "IPAWS", "GTFS_RT", "WZDX"]
    publisher: str | None
    stream: str | None
    source_spec: str | None
    static_feed_version: str | None
    source_identity: tuple[str, ...] | None
    raw_sha256: Digest


def encode_version(fields: VersionFields) -> bytes:
    fields = VersionFields.model_validate(fields.model_dump())
    if not fields.source_identity or any(not value for value in fields.source_identity):
        raise ValueError("Source identity is incomplete")
    if fields.family == "GTFS_RT" and fields.static_feed_version in (None, "", "NOT_APPLICABLE"):
        raise ValueError("GTFS static version required")
    if fields.family != "GTFS_RT" and fields.static_feed_version != "NOT_APPLICABLE":
        raise ValueError("Non-GTFS static context must be literal NOT_APPLICABLE")
    identity = json.dumps(fields.source_identity, ensure_ascii=False, separators=(",", ":"))
    values = (
        fields.family,
        fields.publisher,
        fields.stream,
        fields.source_spec,
        fields.static_feed_version,
        identity,
        fields.raw_sha256,
    )
    if any(value is None or not value for value in values):
        raise ValueError("Seven nonempty identity fields required")
    encoded = bytearray()
    for value in values:
        assert value is not None
        data = value.encode("utf-8")
        encoded.extend(len(data).to_bytes(8, "big"))
        encoded.extend(data)
    return bytes(encoded)


def component_bytes(keys: Sequence[bytes]) -> bytes:
    unique = sorted(set(keys))
    if not unique:
        raise ValueError("An empty component cannot be assigned")
    return (
        DOMAIN
        + len(unique).to_bytes(8, "big")
        + b"".join(len(k).to_bytes(8, "big") + k for k in unique)
    )


def split_for_key(key: str) -> Literal["reserved", "development"]:
    if len(key) != 64 or any(c not in "0123456789abcdef" for c in key):
        raise ValueError("Assignment key must be lowercase SHA256 hex")
    digest = hashlib.sha256(SALT + b"\n" + key.encode("ascii")).digest()
    return "reserved" if digest[0] % 2 == 0 else "development"


class VersionRecord(Model):
    record_id: Text
    fields: VersionFields
    raw_path: Text
    origin: Literal["EXPOSED_LEGACY", "FIXTURE", "REAL_PUBLIC_CAPTURE"]
    exposure: Literal["SEMANTIC", "STRUCTURAL", "UNVERIFIED"] = "UNVERIFIED"
    source_policy_ready: bool = False
    unresolved_membership: bool = True
    reasons: list[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def ready_has_no_blockers(self) -> "VersionRecord":
        if self.source_policy_ready and self.reasons:
            raise ValueError("A source-policy-ready record cannot retain blocking reasons")
        return self


class LinkEvidence(Model):
    left: Text
    right: Text
    kind: Literal["DECLARED_REFERENCE", "SERIES", "EXACT_COPY", "POSSIBLE_MIRROR"]
    evidence: Text
    resolved: bool = False
    blocks_reservation: bool = False


class Assignment(Model):
    initial_record_ids: list[str]
    initial_version_keys_hex: list[str]
    assignment_bytes_hex: str
    assignment_key: Digest
    split: Literal["reserved", "development"]

    @model_validator(mode="after")
    def exact_encoding(self) -> "Assignment":
        keys = [bytes.fromhex(k) for k in self.initial_version_keys_hex]
        if self.initial_version_keys_hex != [
            key.hex() for key in sorted(set(keys))
        ] or self.initial_record_ids != sorted(set(self.initial_record_ids)):
            raise ValueError("Initial assignment members/keys must be sorted and unique")
        data = component_bytes(keys)
        if (
            self.assignment_bytes_hex != data.hex()
            or self.assignment_key != hashlib.sha256(data).hexdigest()
        ):
            raise ValueError("Assignment bytes/key mismatch")
        if self.split != split_for_key(self.assignment_key):
            raise ValueError("Assignment split violates frozen parity")
        return self


class Component(Model):
    record_ids: list[str]
    membership_sha256: Digest
    membership_encoding: Literal["V1_VERSION_KEYS", "PARTIAL_METADATA_RECORDS"]
    status: Literal["development", "reserved", "quarantined", "unassigned"]
    assignment_keys: list[str] = Field(default_factory=list)
    administrative_primary: str | None = None
    proposed_assignment: Assignment | None = None
    reasons: list[str] = Field(default_factory=list)


class RegistryCommit(Model):
    components: list[Component]
    registry_sha256: Digest
    assignment_count: int = Field(ge=0)


class Access(Model):
    record_ids: list[str]
    material_paths_hashes: dict[str, Digest] = Field(min_length=1)
    kind: Literal["STRUCTURAL", "SEMANTIC", "REFERENCE_LABELS", "PREDICTIONS", "SCORES"]
    purpose: Text
    allowed_split: Text
    decision: Literal["ALLOWED", "DENIED"]


class ProjectionEvent(Model):
    version: Literal["selected-feature-projection-v1"] = "selected-feature-projection-v1"
    record_id: Text
    phase: Literal["AUTHORIZED", "DELIVERED", "FAILED"]
    proof_sha256: Digest
    record_sha256: Digest
    membership_sha256: Digest
    parent_sha256: Digest
    transformation_sha256: Digest
    authorization_event_id: Text | None = None
    view_sha256: Digest | None = None
    failure_type: Text | None = None

    @model_validator(mode="after")
    def stage_binding(self) -> "ProjectionEvent":
        if (self.phase == "AUTHORIZED") != (self.authorization_event_id is None):
            raise ValueError("Projection terminal event requires authorization reference")
        if (self.phase == "DELIVERED") != (self.view_sha256 is not None):
            raise ValueError("Only delivered projection binds an output view")
        if (self.phase == "FAILED") != (self.failure_type is not None):
            raise ValueError("Only failed projection records a failure type")
        return self


class Event(Model):
    event_id: str
    when: AwareDatetime
    actor: Text
    role: Text
    session: Text
    kind: Literal["VERSION", "LINK", "ASSIGNMENT", "ACCESS", "CONTEXT", "PROJECTION"]
    data: dict[str, object]


def _canonical(value: object) -> bytes:
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()


class ContextResolution(Model):
    previous_record_sha256: Digest
    replacement: VersionRecord
    proof_paths_hashes: dict[str, Digest] = Field(min_length=1)
    reason: Text


def _resolve(old: VersionRecord, resolution: ContextResolution, assigned: bool) -> VersionRecord:
    new = resolution.replacement
    if (
        hashlib.sha256(_canonical(old.model_dump(mode="json"))).hexdigest()
        != resolution.previous_record_sha256
    ):
        raise ValueError("Context resolution expected record changed")
    for name in ("record_id", "raw_path", "origin", "exposure"):
        if getattr(old, name) != getattr(new, name):
            raise ValueError("Context cannot replace raw/origin/exposure identity")
    before, after = old.fields.model_dump(), new.fields.model_dump()
    for name, value in before.items():
        if value is not None and after[name] != value:
            raise ValueError("Context cannot replace a known identity field")
    if assigned and before != after:
        raise ValueError("Assigned source identity is frozen")
    context_reasons = (
        "STATIC_CONTEXT_UNKNOWN",
        "PUBLISHER_BINDING_UNKNOWN",
        "SOURCE_SPEC_UNKNOWN",
        "MEMBERSHIP_CHECK_PENDING",
        "UNRESOLVED_REFERENCE_MEMBERSHIP",
    )
    if any(
        reason not in new.reasons and not reason.startswith(context_reasons)
        for reason in old.reasons
    ):
        raise ValueError("Context cannot erase non-context failures or clock conflicts")
    return new


class GroupRegistry:
    def __init__(self, path: Path) -> None:
        self.path = path
        self.lock = path.with_suffix(path.suffix + ".lock")
        if path.is_symlink() or self.lock.is_symlink():
            raise ValueError("Registry/log lock cannot be symlinks")
        guard_registry_snapshot(path)

    def events(self) -> list[Event]:
        guard_registry_snapshot(self.path)
        if not self.path.exists():
            return []
        data = self.path.read_bytes()
        if data and not data.endswith(b"\n"):
            raise ValueError("Incomplete registry tail retained; refusing to skip/repair")
        previous = ZERO
        events: list[Event] = []
        event_ids: set[str] = set()
        for line in data.splitlines():
            envelope = json.loads(line)
            if set(envelope) != {"previous", "sha256", "event"} or envelope["previous"] != previous:
                raise ValueError("Registry chain invalid")
            digest = hashlib.sha256(
                bytes.fromhex(previous) + _canonical(envelope["event"])
            ).hexdigest()
            if digest != envelope["sha256"]:
                raise ValueError("Registry event hash changed")
            event = Event.model_validate_json(json.dumps(envelope["event"]))
            if event.event_id in event_ids:
                raise ValueError("Duplicate registry event ID")
            event_ids.add(event.event_id)
            events.append(event)
            previous = digest
        return events

    def _append(self, events: Sequence[Event]) -> None:
        self.events()  # integrity before append, never truncate failed tails
        lines = self.path.read_bytes().splitlines() if self.path.exists() else []
        previous = json.loads(lines[-1])["sha256"] if lines else ZERO
        with self.path.open("ab") as handle:
            for event in events:
                checked = Event.model_validate(event.model_dump())
                value = checked.model_dump(mode="json")
                digest = hashlib.sha256(bytes.fromhex(previous) + _canonical(value)).hexdigest()
                handle.write(
                    _canonical({"previous": previous, "sha256": digest, "event": value}) + b"\n"
                )
                previous = digest
            handle.flush()
            os.fsync(handle.fileno())

    def _state(
        self,
    ) -> tuple[dict[str, VersionRecord], list[LinkEvidence], list[Assignment], set[str]]:
        versions: dict[str, VersionRecord] = {}
        link_states: dict[tuple[str, str, str, str], LinkEvidence] = {}
        assignments: list[Assignment] = []
        semantic: set[str] = set()
        projection_authorizations: dict[str, ProjectionEvent] = {}
        projection_terminals: set[str] = set()
        for event in self.events():
            if event.kind == "VERSION":
                version = VersionRecord.model_validate_json(json.dumps(event.data))
                if version.record_id in versions:
                    raise ValueError("Duplicate version event")
                versions[version.record_id] = version
            elif event.kind == "LINK":
                link = LinkEvidence.model_validate_json(json.dumps(event.data))
                if link.left not in versions or link.right not in versions:
                    raise ValueError("Link references unknown version")
                link_states[
                    (
                        min(link.left, link.right),
                        max(link.left, link.right),
                        link.kind,
                        link.evidence,
                    )
                ] = link
            elif event.kind == "ASSIGNMENT":
                assignment = Assignment.model_validate_json(json.dumps(event.data))
                keys = [
                    encode_version(versions[r].fields).hex() for r in assignment.initial_record_ids
                ]
                if sorted(set(keys)) != sorted(set(assignment.initial_version_keys_hex)):
                    raise ValueError("Assignment initial members do not match version keys")
                assignments.append(assignment)
            elif event.kind == "CONTEXT":
                resolution = ContextResolution.model_validate_json(json.dumps(event.data))
                record_id = resolution.replacement.record_id
                if record_id not in versions:
                    raise ValueError("Context references unknown record")
                assigned = any(record_id in a.initial_record_ids for a in assignments)
                versions[record_id] = _resolve(versions[record_id], resolution, assigned)
            elif event.kind == "PROJECTION":
                projection = ProjectionEvent.model_validate_json(json.dumps(event.data))
                if projection.record_id not in versions:
                    raise ValueError("Projection references unknown source record")
                if projection.phase == "AUTHORIZED":
                    projection_authorizations[event.event_id] = projection
                else:
                    auth_id = projection.authorization_event_id or ""
                    auth = projection_authorizations.get(auth_id)
                    excluded = {"phase", "authorization_event_id", "view_sha256", "failure_type"}
                    if (
                        auth is None
                        or auth_id in projection_terminals
                        or auth.model_dump(exclude=excluded)
                        != projection.model_dump(exclude=excluded)
                    ):
                        raise ValueError("Projection terminal has no matching unused authorization")
                    projection_terminals.add(auth_id)
                # Conservative exposure of the selected record only, even if interrupted.
                semantic.add(projection.record_id)
            else:
                access = Access.model_validate_json(json.dumps(event.data))
                if access.decision == "ALLOWED" and access.kind != "STRUCTURAL":
                    semantic.update(access.record_ids)
        return versions, list(link_states.values()), assignments, semantic

    def components(self) -> list[Component]:
        versions, links, assignments, semantic = self._state()
        parents = {key: key for key in versions}

        def root(key: str) -> str:
            while parents[key] != key:
                parents[key] = parents[parents[key]]
                key = parents[key]
            return key

        for link in links:
            a, b = root(link.left), root(link.right)
            parents[max(a, b)] = min(a, b)
        groups: dict[str, list[str]] = defaultdict(list)
        for record_id in versions:
            groups[root(record_id)].append(record_id)
        component_links: dict[str, list[LinkEvidence]] = defaultdict(list)
        for link in links:
            component_links[root(link.left)].append(link)
        result: list[Component] = []
        for ids in sorted(groups.values(), key=lambda v: min(v)):
            ids = sorted(ids)
            members = [versions[k] for k in ids]
            inherited = [a for a in assignments if set(a.initial_record_ids) & set(ids)]
            keys = sorted({a.assignment_key for a in inherited})
            splits = {a.split for a in inherited}
            exposed = any(
                v.exposure != "STRUCTURAL"
                or v.origin in ("EXPOSED_LEGACY", "FIXTURE")
                or v.record_id in semantic
                for v in members
            )
            reasons: list[str] = []
            local_links = component_links[root(ids[0])]
            if any(link.blocks_reservation for link in local_links):
                reasons.append("SOURCE_IDENTITY_OR_EVENT_CLOCK_CONFLICT")
            if len(splits) > 1 or (exposed and "reserved" in splits):
                reasons.append("PROHIBITED_SPLIT_OR_EXPOSURE_MERGE_LEAKAGE")
            uncertain = any(
                link.kind == "POSSIBLE_MIRROR" and not link.resolved for link in local_links
            )
            if uncertain:
                reasons.append("UNRESOLVED_PLAUSIBLE_MIRROR")
            if any(v.unresolved_membership for v in members) and not exposed:
                reasons.append("UNRESOLVED_COMPONENT_MEMBERSHIP")
            encoded: list[bytes] = []
            for version in members:
                if not exposed and not version.source_policy_ready:
                    reasons.append("SOURCE_POLICY_NOT_READY")
                try:
                    encoded.append(encode_version(version.fields))
                except ValueError as error:
                    if not exposed:
                        reasons.append(f"IDENTITY_UNASSIGNABLE: {error}")
            proposed = None
            status: Literal["development", "reserved", "quarantined"]
            if reasons:
                status = "quarantined"
            elif exposed:
                status = "development"
            elif inherited:
                status = inherited[0].split
            else:
                data = component_bytes(encoded)
                key = hashlib.sha256(data).hexdigest()
                status = split_for_key(key)
                proposed = Assignment(
                    initial_record_ids=ids,
                    initial_version_keys_hex=[k.hex() for k in sorted(set(encoded))],
                    assignment_bytes_hex=data.hex(),
                    assignment_key=key,
                    split=status,
                )
            membership = hashlib.sha256(
                _canonical(
                    [
                        {"record_id": v.record_id, "fields": v.fields.model_dump(mode="json")}
                        for v in members
                    ]
                )
            ).hexdigest()
            membership_encoding: Literal["V1_VERSION_KEYS", "PARTIAL_METADATA_RECORDS"] = (
                "PARTIAL_METADATA_RECORDS"
            )
            if len(encoded) == len(members):
                membership = hashlib.sha256(component_bytes(encoded)).hexdigest()
                membership_encoding = "V1_VERSION_KEYS"
            result.append(
                Component(
                    record_ids=ids,
                    membership_sha256=membership,
                    membership_encoding=membership_encoding,
                    status="unassigned" if proposed is not None else status,
                    assignment_keys=keys,
                    administrative_primary=min(keys) if keys else None,
                    proposed_assignment=proposed,
                    reasons=sorted(set(reasons)),
                )
            )
        return result

    def ingest(
        self,
        versions: Sequence[VersionRecord],
        links: Sequence[LinkEvidence],
        *,
        actor: str,
        role: str,
        session: str,
        expected_registry_sha256: str | None = None,
    ) -> list[Component]:
        return self.ingest_with_receipt(
            versions,
            links,
            actor=actor,
            role=role,
            session=session,
            expected_registry_sha256=expected_registry_sha256,
        ).components

    def ingest_with_receipt(
        self,
        versions: Sequence[VersionRecord],
        links: Sequence[LinkEvidence],
        *,
        actor: str,
        role: str,
        session: str,
        expected_registry_sha256: str | None = None,
    ) -> RegistryCommit:
        """Return commit metadata before another writer can change the registry."""
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with _process_lock(self.lock):
            if expected_registry_sha256 is not None:
                current = self.path.read_bytes() if self.path.exists() else b""
                if hashlib.sha256(current).hexdigest() != expected_registry_sha256:
                    raise ValueError(
                        "Registry changed after membership screening; refuse stale commit"
                    )
            existing, _, _, _ = self._state()
            pending: list[Event] = []

            def event(
                kind: Literal["VERSION", "LINK", "ASSIGNMENT", "ACCESS", "CONTEXT"],
                data: dict[str, object],
            ) -> Event:
                return Event(
                    event_id=str(uuid4()),
                    when=datetime.now(UTC),
                    actor=actor,
                    role=role,
                    session=session,
                    kind=kind,
                    data=data,
                )

            for value in versions:
                version = VersionRecord.model_validate(value.model_dump())
                old = existing.get(version.record_id)
                if old is not None:
                    if old != version:
                        raise ValueError("Version ID already bound to different metadata")
                    continue
                existing[version.record_id] = version
                pending.append(event("VERSION", version.model_dump(mode="json")))
            for link_value in links:
                link = LinkEvidence.model_validate(link_value.model_dump())
                if link.left not in existing or link.right not in existing:
                    raise ValueError("Cannot invent missing endpoint for a link")
                pending.append(event("LINK", link.model_dump(mode="json")))
            self._append(pending)
            assignment_events = []
            for component in self.components():
                if component.proposed_assignment is not None:
                    assignment_events.append(
                        event("ASSIGNMENT", component.proposed_assignment.model_dump(mode="json"))
                    )
            self._append(assignment_events)
            return RegistryCommit(
                components=self.components(),
                registry_sha256=hashlib.sha256(self.path.read_bytes()).hexdigest(),
                assignment_count=len(self._state()[2]),
            )

    def resolve_context(
        self, resolution: ContextResolution, *, actor: str, role: str, session: str
    ) -> list[Component]:
        checked = ContextResolution.model_validate(resolution.model_dump())
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with _process_lock(self.lock):
            versions, _, assignments, _ = self._state()
            record_id = checked.replacement.record_id
            if record_id not in versions:
                raise ValueError("Unknown context-resolution record")
            _resolve(
                versions[record_id],
                checked,
                any(record_id in a.initial_record_ids for a in assignments),
            )
            self._append(
                [
                    Event(
                        event_id=str(uuid4()),
                        when=datetime.now(UTC),
                        actor=actor,
                        role=role,
                        session=session,
                        kind="CONTEXT",
                        data=checked.model_dump(mode="json"),
                    )
                ]
            )
        return self.ingest([], [], actor=actor, role=role, session=session)

    def record_access(
        self,
        access: Access,
        *,
        actor: str,
        role: str,
        session: str,
        expected_registry_sha256: str | None = None,
    ) -> str:
        checked = Access.model_validate(access.model_dump())
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with _process_lock(self.lock):
            if expected_registry_sha256 is not None:
                current = self.path.read_bytes() if self.path.exists() else b""
                if hashlib.sha256(current).hexdigest() != expected_registry_sha256:
                    raise ValueError("Registry changed after screening; refuse stale access")
            components: list[Component] = []
            protected_material = False
            if checked.record_ids:
                versions, _, _, _ = self._state()
                if any(r not in versions for r in checked.record_ids):
                    raise ValueError("Access references unknown source record")
                if checked.kind != "STRUCTURAL":
                    all_components = self.components()
                    components = [
                        c for c in all_components if set(c.record_ids) & set(checked.record_ids)
                    ]
                    protected_ids = {
                        record_id
                        for c in all_components
                        if c.status != "development"
                        for record_id in c.record_ids
                    }
                    protected_paths = {
                        str(Path(versions[r].raw_path.split("#", 1)[0]).resolve())
                        for r in protected_ids
                    }
                    protected_hashes = {versions[r].fields.raw_sha256 for r in protected_ids}
                    protected_material = any(
                        str(Path(path.split("#", 1)[0]).resolve()) in protected_paths
                        or digest in protected_hashes
                        for path, digest in checked.material_paths_hashes.items()
                    )
            blocked = checked.kind != "STRUCTURAL" and (
                not checked.record_ids
                or protected_material
                or any(c.status != "development" for c in components)
            )
            checked = checked.model_copy(
                update={
                    "decision": "DENIED" if blocked else "ALLOWED",
                    "allowed_split": "STRUCTURAL_ONLY"
                    if checked.kind == "STRUCTURAL"
                    else ("BLOCKED" if blocked else "development"),
                }
            )
            self._append(
                [
                    Event(
                        event_id=str(uuid4()),
                        when=datetime.now(UTC),
                        actor=actor,
                        role=role,
                        session=session,
                        kind="ACCESS",
                        data=checked.model_dump(mode="json"),
                    )
                ]
            )
            if blocked:
                raise PermissionError(
                    "Semantic access blocked: reservation/quarantine and "
                    "method/input-transform freeze gate"
                )
            return hashlib.sha256(self.path.read_bytes()).hexdigest()
