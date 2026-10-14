"""Logged receipt-bound structural metadata, separate from reservation/semantics.

No request or model invocation occurs here. All records retain a membership gate;
this boundary cannot by itself grant source eligibility or fresh quota credit.
"""

import hashlib
import json
from pathlib import Path
from typing import Literal
from urllib.parse import unquote, urlparse

from pydantic import BaseModel, ConfigDict, Field

from saferev.cap_carrier import inspect_cap_carrier
from saferev.cap_policy import Digest
from saferev.capture_binding import CaptureReceipt, bind_capture
from saferev.capture_worker import CaptureConfig, FeedConfig
from saferev.group_registry import Access, GroupRegistry, VersionFields, VersionRecord
from saferev.gtfs_policy import GtfsContext, GtfsSource, decode_gtfs
from saferev.mechanical_groups import MetadataNode, _cap_node, token
from saferev.wzdx_policy import WzdxContext, WzdxSource, decode_wzdx

ENDPOINTS = {
    "NWS": "https://api.weather.gov/alerts/active",
    "IPAWS": "https://www.fema.gov/api/open/v1/IpawsArchivedAlerts",
    "GTFS_RT": "https://cdn.mbta.com/realtime/Alerts.pb",
    "WZDX": "https://iowa-atms.cloud-q-free.com/api/rest/dataprism/wzdx/wzdxfeed",
}


class IntakeIssue(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    path: str
    reason: str


class StructuralIntake(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    attempt_id: str
    config_sha256: Digest
    status: Literal["BOUND_STRUCTURAL_ONLY", "CAPTURE_UNUSABLE"]
    retained_receipt: dict[str, object]
    material_hashes: dict[str, Digest]
    nodes: list[MetadataNode] = Field(default_factory=list)
    issues: list[IntakeIssue] = Field(default_factory=list)
    automatic_assignment: Literal[False] = False
    benchmark_eligibility: Literal["NOT_ASSESSED"] = "NOT_ASSESSED"


def _access(
    registry: GroupRegistry,
    materials: dict[str, str],
    purpose: str,
    actor: str,
    session: str,
) -> None:
    registry.record_access(
        Access(
            record_ids=[],
            material_paths_hashes=materials,
            kind="STRUCTURAL",
            purpose=purpose,
            allowed_split="structural only; membership not assigned",
            decision="ALLOWED",
        ),
        actor=actor,
        role="receipt_bound_metadata",
        session=session,
    )


def _node(
    receipt: CaptureReceipt,
    feed: FeedConfig,
    path: str,
    identity: tuple[str, ...] | None,
    spec: str | None,
    digest: str,
    reasons: list[str],
    *,
    template: MetadataNode | None = None,
) -> MetadataNode:
    fields = VersionFields(
        family=receipt.family,
        publisher=feed.publisher,
        stream=receipt.stream,
        source_spec=spec,
        static_feed_version=None if receipt.family == "GTFS_RT" else "NOT_APPLICABLE",
        source_identity=identity,
        raw_sha256=digest,
    )
    version = VersionRecord(
        record_id=token("fresh-capture-record", receipt.config_sha256, receipt.id, path),
        fields=fields,
        raw_path=f"{receipt.raw_path}#{path}",
        origin="REAL_PUBLIC_CAPTURE",
        exposure="STRUCTURAL",
        source_policy_ready=False,
        unresolved_membership=True,
        reasons=sorted(
            set(["MEMBERSHIP_CHECK_PENDING: source policy/context and complete grouping", *reasons])
        ),
    )
    values = {} if template is None else template.model_dump(exclude={"version"})
    return MetadataNode.model_validate({"version": version.model_dump(), **values})


def inspect_fresh_capture(
    store: Path,
    attempt_id: str,
    *,
    expected_config_sha256: str,
    registry: GroupRegistry,
    actor: str,
    session: str,
) -> StructuralIntake:
    """Prelog access, rebind immutable receipt/body, return structural keys only.

    Caller pins the configuration externally. In-process decoding does not expose
    fresh text to a person/model. Result metadata is not source authentication or
    clean role isolation. Failure receipts remain in the original capture store.
    """
    resolved = store.resolve()
    if any(
        resolved == root.resolve() or root.resolve() in resolved.parents
        for root in (Path("data/raw"), Path("outputs"), Path("docs"))
    ):
        raise ValueError("Fresh intake cannot adopt exposed legacy/evidence folders")
    materials = {str(store / "config.json"): expected_config_sha256}
    _access(
        registry,
        materials,
        "Begin receipt and raw-byte integrity binding; no semantic access",
        actor,
        session,
    )
    binding = bind_capture(store, attempt_id, expected_config_sha256=expected_config_sha256)
    result = StructuralIntake(
        attempt_id=attempt_id,
        config_sha256=expected_config_sha256,
        status="BOUND_STRUCTURAL_ONLY" if binding.capture_usable else "CAPTURE_UNUSABLE",
        retained_receipt=binding.retained_receipt,
        material_hashes=materials.copy(),
        issues=[
            IntakeIssue(path="", reason=issue)
            for issue in [*binding.binding_issues, *binding.capture_issues]
        ],
    )
    if binding.body is not None:
        raw_path = str(store / str(binding.retained_receipt.get("raw_path")))
        result.material_hashes[raw_path] = hashlib.sha256(binding.body).hexdigest()
        _access(
            registry,
            result.material_hashes,
            "Bound receipt/body structural decoder access; retain partial/error evidence",
            actor,
            session,
        )
    if not binding.capture_usable or binding.receipt is None or binding.body is None:
        return result
    receipt, body = binding.receipt, binding.body
    config_data = (store / "config.json").read_bytes()
    if hashlib.sha256(config_data).hexdigest() != expected_config_sha256:
        raise ValueError("Configuration changed after binding")
    config = CaptureConfig.model_validate_json(config_data)
    feed = next(f for f in config.feeds if f.stream_id == receipt.stream)
    if feed.endpoint != ENDPOINTS[feed.family]:
        raise ValueError("Endpoint is outside the four-source intake contract")
    assert receipt.sha256 is not None
    # Keep the envelope as a separate non-version record. Shared envelope hashes
    # do not automatically join otherwise unrelated entities in that envelope.
    container = _node(
        receipt,
        feed,
        "/RAW_MATERIAL",
        None,
        None,
        receipt.sha256,
        ["RAW_CONTAINER_NOT_A_SOURCE_VERSION"],
    )
    container.copy_keys = [token("RAW_ENVELOPE", receipt.family, receipt.sha256)]
    result.nodes.append(container)
    if receipt.family in ("NWS", "IPAWS"):
        carrier = inspect_cap_carrier(
            store, attempt_id, expected_config_sha256=expected_config_sha256
        )
        if carrier.binding != binding:
            raise ValueError("Receipt/body changed during carrier binding")
        result.issues.extend(
            IntakeIssue(path=i.field_path, reason=i.reason) for i in carrier.issues
        )
        for embedded in carrier.embedded_caps:
            if embedded.cap is None or embedded.cap.record is None:
                result.issues.append(
                    IntakeIssue(path=embedded.field_path, reason="DERIVED_CAP_NOT_DECODABLE")
                )
                continue
            record = embedded.cap.record
            template = _cap_node(
                embedded.derived_bytes,
                Path(str(receipt.raw_path)),
                embedded.field_path,
                receipt.family,
            )
            result.nodes.append(
                _node(
                    receipt,
                    feed,
                    embedded.field_path,
                    (record.sender, record.identifier, record.sent.lexical or ""),
                    "1.2",
                    embedded.derived_sha256,
                    [*embedded.cap.failures, *record.diagnostics],
                    template=template,
                )
            )
        if receipt.family == "NWS":
            _nws_index(result, receipt, feed, carrier.envelope)
    elif receipt.family == "GTFS_RT":
        snapshot = decode_gtfs(
            GtfsSource(
                data=body,
                context=GtfsContext(
                    publisher=feed.publisher,
                    stream_id=receipt.stream,
                    endpoint=receipt.endpoint,
                    raw_path=str(receipt.raw_path),
                    raw_sha256=receipt.sha256,
                    capture_id=receipt.id,
                    retrieved_at=receipt.finished,
                    receipt_bound=True,
                    truncated=bool(receipt.truncated),
                    response_status=receipt.http_status,
                ),
            )
        )
        problems = [*snapshot.issues, *snapshot.context_gaps]
        result.issues.extend(IntakeIssue(path="", reason=i) for i in problems)
        spec = snapshot.retained_header.get("gtfs_realtime_version")
        for entity in snapshot.entities:
            node = _node(
                receipt,
                feed,
                entity.path,
                (entity.entity_id, entity.content_sha256),
                spec if isinstance(spec, str) else None,
                receipt.sha256,
                [*problems, *entity.issues],
            )
            node.possible_keys = [token("GTFS_ENTITY_POSSIBLE", entity.entity_id)]
            if entity.alert and entity.alert.get("informed_entity"):
                node.scope_key = token(
                    "GTFS_COMPLETE_SELECTORS_UNKNOWN_STATIC",
                    json.dumps(
                        entity.alert["informed_entity"], sort_keys=True, separators=(",", ":")
                    ),
                )
            result.nodes.append(node)
    else:
        road = decode_wzdx(
            WzdxSource(
                data=body,
                context=WzdxContext(
                    publisher=feed.publisher,
                    stream_id=receipt.stream,
                    endpoint=receipt.endpoint,
                    raw_path=str(receipt.raw_path),
                    raw_sha256=receipt.sha256,
                    capture_id=receipt.id,
                    retrieved_at=receipt.finished,
                    receipt_bound=True,
                    truncated=bool(receipt.truncated),
                    response_status=receipt.http_status,
                ),
            )
        )
        problems = [*road.issues, *road.context_gaps]
        result.issues.extend(IntakeIssue(path="", reason=i) for i in problems)
        for feature in road.features:
            identity = (
                (
                    feature.source_organization,
                    feature.data_source_id,
                    feature.event_id,
                    feature.content_sha256,
                )
                if feature.source_organization and feature.data_source_id and feature.event_id
                else None
            )
            node = _node(
                receipt,
                feed,
                feature.path,
                identity,
                road.declared_version,
                receipt.sha256,
                [*problems, *feature.issues],
            )
            node.copy_keys = [token("WZDX_CANONICAL_FEATURE", feature.content_sha256)]
            spatial = {
                key: feature.scope.get(key) for key in ("road_names", "direction", "geometry")
            }
            if all(spatial.values()):
                node.scope_key = token(
                    "WZDX_EXACT_SPATIAL_SCOPE",
                    json.dumps(spatial, sort_keys=True, separators=(",", ":")),
                )
            if identity:
                node.series_keys = [token("WZDX_DECLARED_SERIES", "Iowa DOT", *identity[:3])]
                if feature.event_update:
                    node.native_version_keys = [
                        token(
                            "WZDX_EVENT_CLOCK",
                            "Iowa DOT",
                            identity[1],
                            identity[2],
                            feature.event_update.isoformat(),
                        )
                    ]
            result.nodes.append(node)
    return StructuralIntake.model_validate(result.model_dump())


def _nws_index(
    result: StructuralIntake,
    receipt: CaptureReceipt,
    feed: FeedConfig,
    value: dict[str, object] | None,
) -> None:
    if value is None:
        return
    rows = value.get("features")
    if not isinstance(rows, list):
        return  # carrier retains decoding/root/shape failures
    if len(rows) > 1000:
        return  # same bound as the carrier
    for index, feature in enumerate(rows):
        node = _node(
            receipt,
            feed,
            f"/features/{index}",
            None,
            None,
            receipt.sha256 or "",
            ["CAP_BODY_RECEIPTS_REQUIRED"],
        )
        identifier = feature.get("id") if isinstance(feature, dict) else None
        if isinstance(identifier, str):
            uri = urlparse(identifier)
            if (
                uri.scheme == "https"
                and uri.netloc == "api.weather.gov"
                and uri.path.startswith("/alerts/")
            ):
                node.possible_keys = [
                    token("NWS_OPAQUE_ID", unquote(uri.path.removeprefix("/alerts/")))
                ]
        result.nodes.append(node)
