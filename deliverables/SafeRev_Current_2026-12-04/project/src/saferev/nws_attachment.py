"""Read-only NWS body metadata assessment; retained index stubs are never replaced.

Attachment provenance is not a version-identity or revision edge. Existing mirror
rules still screen every registered node, including quarantined index stubs. This
checkpoint grants neither membership, source-policy readiness nor semantic access.
"""

import hashlib
import re
from pathlib import Path
from typing import Literal
from urllib.parse import unquote, urlparse

from pydantic import BaseModel, ConfigDict, Field

from saferev.cap_policy import CapCaptureContext, CapSource, decode_cap
from saferev.cap_validation import validate_cap_fields
from saferev.capture_worker import CaptureConfig
from saferev.group_registry import Access, GroupRegistry, LinkEvidence, VersionRecord
from saferev.mechanical_groups import MetadataNode, _cap_node, token
from saferev.metadata_index import load_registered_index, screen_registered_intake
from saferev.nws_body import NwsBodyCard
from saferev.nws_body_binding import bind_nws_body
from saferev.source_schema import validate_cap_schema
from saferev.static_acceptance import FilePin


class AdvertisementAttachment(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    advertising_record_id: str
    advertised_field_path: str
    relation: Literal["NON_VERSION_ADVERTISEMENT"] = "NON_VERSION_ADVERTISEMENT"


class NwsAttachmentAssessment(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    attempt_id: str
    attachments: list[AdvertisementAttachment] = Field(default_factory=list)
    node: MetadataNode | None = None
    candidate_links: list[LinkEvidence] = Field(default_factory=list)
    issues: list[str] = Field(default_factory=list)
    context_gaps: list[str] = Field(default_factory=list)
    proof_paths_hashes: dict[str, str] = Field(default_factory=dict)
    screened_registry_sha256: str | None = None
    retained_existing_records: int = 0
    membership: Literal["NOT_COMMITTED"] = "NOT_COMMITTED"
    source_policy: Literal["REQUIRES_COHORT_ACCEPTANCE"] = "REQUIRES_COHORT_ACCEPTANCE"
    eligible_real_pairs: Literal[0] = 0
    semantic_access: Literal[False] = False


def _pinned_read(path: Path, digest: str) -> bytes:
    if path.is_symlink():
        raise ValueError("Attachment proof cannot be a symlink")
    with path.open("rb") as handle:
        data = handle.read(200_001)
    if len(data) > 200_000 or hashlib.sha256(data).hexdigest() != digest:
        raise ValueError("Attachment proof changed or exceeds size bound")
    return data


def assess_nws_attachment(
    store: Path,
    attempt_id: str,
    *,
    expected_card_sha256: str,
    registry_index: FilePin,
    registry: GroupRegistry,
    actor: str,
    session: str,
) -> NwsAttachmentAssessment:
    """Bind bytes, log metadata access, assess CAP fields and screen a full index.

    No caller-provided node/policy success is accepted. Output is a snapshot proposal
    only; any future commit must recompute complete cohort checks under its own CAS.
    """
    pin = FilePin.model_validate(registry_index.model_dump())
    bound = bind_nws_body(
        store,
        attempt_id,
        expected_card_sha256=expected_card_sha256,
        registry=registry,
        actor=actor,
        session=session,
    )
    answer = NwsAttachmentAssessment(
        attempt_id=attempt_id,
        proof_paths_hashes=bound.proof_paths_hashes.copy(),
        issues=[*bound.binding_issues, *bound.capture_issues],
    )
    if not bound.capture_usable or bound.body is None:
        return answer
    # Re-read mutable proof paths against the verified hashes before using context.
    card_data = _pinned_read(store / "card.json", expected_card_sha256)
    card = NwsBodyCard.model_validate_json(card_data)
    config_path = Path(card.index.store) / "config.json"
    config_data = _pinned_read(config_path, card.index.config_sha256)
    config = CaptureConfig.model_validate_json(config_data)
    feed = next(f for f in config.feeds if f.family == "NWS")
    receipt = bound.receipt
    assert receipt.sha256 is not None and receipt.raw_path is not None
    materials = {**answer.proof_paths_hashes, str(config_path): card.index.config_sha256}
    registry.record_access(
        Access(
            record_ids=[],
            material_paths_hashes=materials,
            kind="STRUCTURAL",
            purpose="CAP metadata/schema and non-version advertisement attachment screening",
            allowed_split="structural only; no semantic delivery",
            decision="ALLOWED",
        ),
        actor=actor,
        role="nws_attachment",
        session=session,
    )
    old = load_registered_index(
        Path(pin.path),
        expected_sha256=pin.sha256,
        registry=registry,
        actor=actor,
        session=session,
    )
    head = hashlib.sha256(registry.path.read_bytes()).hexdigest()
    answer.proof_paths_hashes.update(materials)
    answer.proof_paths_hashes[pin.path] = pin.sha256
    answer.retained_existing_records = len(old)
    # Provenance identifies the advertising feature, which may advertise a parent
    # reference rather than its own body. It must never imply the same CAP version.
    parent_raw = Path(card.index.store).resolve() / "raw" / card.index.body_sha256
    by_id = {n.version.record_id: n for n in old}
    for path in receipt.provenance:
        match = re.fullmatch(r"(/features/\d+)/(?:id|properties/references/\d+/@id)", path)
        if match is None:
            raise ValueError("Unsupported advertisement provenance path")
        parent = by_id.get(
            token(
                "fresh-capture-record",
                card.index.config_sha256,
                card.index.attempt_id,
                match[1],
            )
        )
        if (
            parent is None
            or parent.version.raw_path != f"{parent_raw}#{match[1]}"
            or parent.version.fields.family != "NWS"
            or parent.version.fields.raw_sha256 != card.index.body_sha256
            or parent.version.origin != "REAL_PUBLIC_CAPTURE"
        ):
            raise ValueError("Advertising index stub is absent from complete registry metadata")
        answer.attachments.append(
            AdvertisementAttachment(
                advertising_record_id=parent.version.record_id,
                advertised_field_path=path,
            )
        )
    context = CapCaptureContext(
        family="NWS",
        carrier="receipt-bound advertised CAP body",
        stream_id=feed.stream_id,
        raw_path=receipt.raw_path,
        raw_sha256=receipt.sha256,
        capture_id=receipt.id,
        retrieved_at=receipt.finished_at,
        endpoint=receipt.url,
        response_status=receipt.http_status,
        truncated=False,
        stream_bound_to_capture=True,
    )
    decoded = decode_cap(bound.body, context)
    record = decoded.record
    answer.issues.extend(decoded.failures)
    if record is None:
        answer.issues.append("CAP_RECORD_UNAVAILABLE")
    else:
        source = CapSource(data=bound.body, context=context)
        schema = validate_cap_schema(source)
        fields = validate_cap_fields(source)
        if schema.status != "VALID_SYNTAX":
            answer.issues.append("CAP_SCHEMA_NOT_VALID")
        answer.issues.extend(i.reason for i in fields.issues)
        answer.context_gaps.extend(fields.policy_gaps)
        answer.issues.extend(record.diagnostics)
        if record.identifier != unquote(urlparse(receipt.url).path.removeprefix("/alerts/")):
            answer.issues.append("ADVERTISED_IDENTIFIER_MISMATCH")
        if record.status != "Actual" or record.scope != "Public":
            answer.issues.append("SOURCE_NOT_ACTUAL_PUBLIC")
        if record.sent.utc is None or record.sent.utc > receipt.finished_at:
            answer.issues.append("SOURCE_CLOCK_INVALID")
        template = _cap_node(bound.body, Path(receipt.raw_path), "", "NWS")
        node = MetadataNode.model_validate(template.model_dump())
        node.version = VersionRecord.model_validate(
            {
                "record_id": token("nws-body-record", expected_card_sha256, receipt.id),
                "fields": {
                    "family": "NWS",
                    "publisher": feed.publisher,
                    "stream": feed.stream_id,
                    "source_spec": "1.2",
                    "static_feed_version": "NOT_APPLICABLE",
                    "source_identity": (
                        record.sender,
                        record.identifier,
                        record.sent.lexical or "",
                    ),
                    "raw_sha256": receipt.sha256,
                },
                "raw_path": receipt.raw_path,
                "origin": "REAL_PUBLIC_CAPTURE",
                "exposure": "STRUCTURAL",
                "source_policy_ready": False,
                "unresolved_membership": True,
                "reasons": sorted(
                    set(
                        [
                            "MEMBERSHIP_CHECK_PENDING: COMPLETE_COHORT_ACCEPTANCE_REQUIRED",
                            *(
                                f"MEMBERSHIP_CHECK_PENDING: CAP_POLICY_CONTEXT: {gap}"
                                for gap in answer.context_gaps
                            ),
                            *answer.issues,
                        ]
                    )
                ),
            }
        )
        # Preserve the URL's claim even when the returned CAP identifies another
        # version; neither identity may evade conservative mirror screening.
        node.possible_keys = sorted(
            set(
                [
                    *node.possible_keys,
                    token(
                        "NWS_OPAQUE_ID",
                        unquote(urlparse(receipt.url).path.removeprefix("/alerts/")),
                    ),
                ]
            )
        )
        answer.node = node
    edges = screen_registered_intake(
        old,
        [] if answer.node is None else [answer.node],
        registry=registry,
    )
    if answer.node is not None:
        answer.candidate_links = [
            edge for edge in edges if answer.node.version.record_id in (edge.left, edge.right)
        ]
    if hashlib.sha256(registry.path.read_bytes()).hexdigest() != head:
        raise ValueError("Registry changed during attachment screening; recompute snapshot")
    answer.screened_registry_sha256 = head
    answer.issues = sorted(set(answer.issues))
    answer.context_gaps = sorted(set(answer.context_gaps))
    return NwsAttachmentAssessment.model_validate(answer.model_dump())
