"""Bind five real WZDx observations to current groups and frozen sequence rules.

All source-bearing output remains sealed. Only opaque endpoint IDs, fixed codes and
aggregate coverage are published. No model, network, claim or registry membership call.
"""

import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path

from saferev.capture_binding import bind_capture
from saferev.capture_worker import CaptureConfig
from saferev.group_registry import Access, GroupRegistry, encode_version
from saferev.mechanical_groups import token
from saferev.metadata_index import load_registered_index
from saferev.policy_inventory import build_policy_inventory
from saferev.sequence_paths import SuccessorEdge, select_structural_sequences
from saferev.wzdx_policy import WzdxContext, WzdxSource

OUT = Path("outputs/real_wzdx_five_capture_v1")
INTAKE_AUDIT = Path("outputs/collection_v6_execution_v1/post_intake_audit_v2/intake_audit.json")
LEDGER = Path("data/collection_registry_v1/events.jsonl")
SESSION = "current-chat-five-real-wzdx-observations-20261016-v1"
DATABASE_PINS = ['979d31cde2ec7f4a39b9e291b41ec7fcc7c30ce0f982c8548e582fe37d8130a6',
 '47b8241b78efee155e471b0177b0a61cc2d14a2e631348ddf654cec752ad4029',
 'd85f569dab7857894f64789b99185d6bdc66fc35068e4287fdad8312df63c8ed',
 'd983e71a64b9da3dabbde4216518022d7da149f7b4893111af7a955269ed4796',
 'bbda203ed76aaa5b114949821e63f5846f5a91db57202bdff42d5b9031947559']
CAPTURES = [('data/collection_v1/seq3-intake-20261014T051154Z',
  'b2dcf1a021f84027b35668bd45c06206',
  '1ef4d4a2e8ec262744ec603f7df7be5b6dd085ea36559556a6efde77a6719fac',
  '2d99105949d12b3a1c08324b4cd4381dc87b51ecf8cabfd9cc4e71f10fe21cce'),
 ('data/collection_v2/seq3-intake-20261014T223936Z',
  'a18414fa80a24ea981229ec3f836a3b9',
  '5def070ced150cb3a7687ddb17319f297d96dae3f27e74a28984b525cf07e60a',
  'af20702f5467970ca71878425a12480d9a807c3922683942554ad6fc00843a00'),
 ('data/collection_v2/seq3-intake-proposed-20261015T123000Z',
  '085875f9f34b4a2487cd12a3f9eb814a',
  '8aea21cae6ae184410ee5494798d1f9bc08077b05acc7498052efaf11c0b51f4',
  'cad807faee40b4711b5eacf0994a9459a04abc7ada02ac35eaab8f0acfc6dcb7'),
 ('data/collection_v2/seq3-intake-proposed-20261015T173000Z',
  'd3965f7f72544f5f9bf6b230d549f1e2',
  'aee845daeff6513f81df7f62d853b97f0a24d5fb3b6756021120336e1144ac20',
  '8f4f2e8e9fb0543de69cbbb272a2e6d6a87b3eb99bb9af3c064719a6549fd2e6'),
 ('data/collection_v2/seq3-intake-proposed-20261016T065500Z',
  '2206223e267e48da92ee6cfba076af1a',
  'ac183aa36a323d34447568224c5553d45084609c652a77071c7599b956a52f20',
  'e88859170408abc548ab7f5d67236152c0020a37010da65afa92713051f48903')]


def digest(path: Path) -> str:
    if path.is_symlink():
        raise ValueError("Source proof cannot be a symlink")
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def save(name: str, value: object) -> None:
    with (OUT / name).open("x") as handle:
        json.dump(value, handle, indent=2, sort_keys=True)
        handle.write("\n")


def main(expected_intake_audit_sha: str) -> None:
    save("started.json", {"session": SESSION, "intake_audit_sha256": expected_intake_audit_sha})
    if digest(INTAKE_AUDIT) != expected_intake_audit_sha:
        raise ValueError("Externally pinned successful intake audit is required")
    audit = json.loads(INTAKE_AUDIT.read_bytes())
    if audit["status"] != "ACTUAL_CLOSED_COHORT_METADATA_AND_EVENTS_VERIFIED":
        raise ValueError("Intake audit has not passed")
    if digest(LEDGER) != audit["audited_registry_sha256"]:
        raise ValueError("Registry differs from intake audit; re-audit before this unit")
    index = audit["current_index"]
    registry = GroupRegistry(LEDGER)
    materials = {str(INTAKE_AUDIT): expected_intake_audit_sha, index["path"]: index["sha256"]}
    for (store_name, _, config_sha, raw_sha), db_sha in zip(CAPTURES, DATABASE_PINS, strict=True):
        store = Path(store_name)
        materials.update(
            {
                str(store / "config.json"): config_sha,
                str(store / "captures.sqlite"): db_sha,
                str(store / "raw" / raw_sha): raw_sha,
            }
        )
    for source in (
        "src/saferev/policy_inventory.py",
        "src/saferev/wzdx_policy.py",
        "src/saferev/sequence_paths.py",
        "src/saferev/source_schema.py",
        "src/saferev/specs/manifest.json",
        "src/saferev/capture_binding.py",
        "src/saferev/group_registry.py",
        "src/saferev/metadata_index.py",
        "src/saferev/mechanical_groups.py",
        str(Path(__file__).relative_to(Path.cwd())),
    ):
        materials[source] = digest(Path(source))
    head = registry.record_access(
        Access(
            record_ids=[],
            material_paths_hashes=materials,
            kind="STRUCTURAL",
            purpose="Receipt-bound WZDx clocks/content/schema inventory; source output sealed",
            allowed_split="STRUCTURAL_ONLY",
            decision="ALLOWED",
        ),
        actor="CURRENT_CHAT_SERIES",
        role="real_wzdx_inventory",
        session=SESSION,
        expected_registry_sha256=audit["audited_registry_sha256"],
    )
    sources: list[WzdxSource] = []
    capture_metadata: dict[str, tuple[str, str]] = {}
    for store_name, attempt, config_sha, raw_sha in CAPTURES:
        store = Path(store_name)
        binding = bind_capture(store, attempt, expected_config_sha256=config_sha)
        receipt = binding.receipt
        if not binding.capture_usable or receipt is None or binding.body is None:
            raise ValueError("Original WZDx receipt no longer usable")
        if receipt.family != "WZDX" or receipt.sha256 != raw_sha or receipt.finished is None:
            raise ValueError("WZDx capture identity mismatch")
        config = CaptureConfig.model_validate_json((store / "config.json").read_bytes())
        feed = next(f for f in config.feeds if f.stream_id == receipt.stream)
        sources.append(
            WzdxSource(
                data=binding.body,
                context=WzdxContext(
                    publisher=feed.publisher,
                    stream_id=feed.stream_id,
                    endpoint=feed.endpoint,
                    raw_path=str(receipt.raw_path),
                    raw_sha256=raw_sha,
                    capture_id=attempt,
                    retrieved_at=receipt.finished,
                    receipt_bound=True,
                    truncated=bool(receipt.truncated),
                    response_status=receipt.http_status,
                ),
            )
        )
        capture_metadata[raw_sha] = (config_sha, attempt)
    if any(digest(Path(p)) != pin for p, pin in materials.items()) or digest(LEDGER) != head:
        raise ValueError("Source or registry changed during binding")
    inventory = build_policy_inventory(wzdx_sources=sources)
    save("source_policy_inventory_sealed.json", inventory.model_dump(mode="json"))
    # Exact in-memory reproduction uses original bytes, not edited saved answers.
    if inventory.model_dump(mode="json") != build_policy_inventory(wzdx_sources=sources).model_dump(
        mode="json"
    ):
        raise ValueError("Source-policy inventory does not reproduce exactly")
    nodes = load_registered_index(
        Path(index["path"]),
        expected_sha256=index["sha256"],
        registry=registry,
        actor="CURRENT_CHAT_SERIES",
        session=SESSION,
    )
    head = digest(LEDGER)
    by_id = {n.version.record_id: n for n in nodes}
    components = registry.components()
    groups = {record: c for c in components for record in c.record_ids}
    # Feature hashes alone are insufficient: bind exact snapshot, namespace, event
    # and original capture path. Ambiguous matches fail rather than guessing.
    endpoints: dict[tuple[str, str, str], list[str]] = {}
    for snapshot in inventory.wzdx.snapshots:
        context = snapshot.context
        config_sha, attempt = capture_metadata[snapshot.observed_sha256]
        for feature in snapshot.features:
            namespace = json.dumps(
                [context.publisher, context.stream_id, context.endpoint, snapshot.declared_version],
                separators=(",", ":"),
            )
            namespace += "|" + json.dumps(
                [feature.source_organization, feature.data_source_id, feature.event_id],
                separators=(",", ":"),
            )
            record_id = token("fresh-capture-record", config_sha, attempt, feature.path)
            node = by_id[record_id]
            expected_identity = (
                feature.source_organization,
                feature.data_source_id,
                feature.event_id,
                feature.content_sha256,
            )
            if (
                node.version.fields.family != "WZDX"
                or node.version.fields.raw_sha256 != snapshot.observed_sha256
                or node.version.fields.publisher != context.publisher
                or node.version.fields.stream != context.stream_id
                or node.version.fields.source_spec != snapshot.declared_version
                or node.version.raw_path != context.raw_path + "#" + feature.path
            ):
                raise ValueError("Feature endpoint does not match the current bound metadata")
            # Incomplete identities are retained as ineligible; valid local pairs
            # below may only use a unique, fully source-bound endpoint.
            if all(expected_identity) and node.version.fields.source_identity != expected_identity:
                raise ValueError("Exact feature identity differs from registered version")
            key = (snapshot.observed_sha256, feature.content_sha256, namespace)
            endpoints.setdefault(key, []).append(record_id)
    pair_rows: list[dict[str, object]] = []
    pair_keys: set[tuple[str, str]] = set()
    contributing: dict[str, set[str]] = {"reserved": set(), "development": set()}
    edges: list[SuccessorEdge] = []
    local_pairs = 0
    for policy, candidate in zip(inventory.pairs, inventory.wzdx.candidates, strict=True):
        if (
            policy.family != "WZDX"
            or policy.parent != candidate.parent_feature
            or policy.child != candidate.child_feature
            or policy.relationship != candidate.disposition
        ):
            raise ValueError("Source-policy candidate correspondence differs")
        if not policy.policy_eligible_local_pair:
            continue
        local_pairs += 1
        parent = endpoints[
            (candidate.parent_snapshot, candidate.parent_feature, candidate.namespace)
        ]
        child = endpoints[(candidate.child_snapshot, candidate.child_feature, candidate.namespace)]
        if len(parent) != 1 or len(child) != 1:
            raise ValueError("Eligible feature endpoint ambiguous")
        a, b = parent[0], child[0]
        va, vb = by_id[a].version, by_id[b].version
        ka, kb = encode_version(va.fields).hex(), encode_version(vb.fields).hex()
        if ka == kb or (ka, kb) in pair_keys:
            raise ValueError("Duplicate/self underlying real version pair")
        pair_keys.add((ka, kb))
        reasons = []
        for version in (va, vb):
            if version.origin != "REAL_PUBLIC_CAPTURE" or version.exposure != "STRUCTURAL":
                reasons.append("ENDPOINT_ORIGIN_OR_EXPOSURE")
            if not version.source_policy_ready or version.unresolved_membership or version.reasons:
                reasons.append("ENDPOINT_POLICY_OR_MEMBERSHIP_NOT_READY")
        component = groups[a]
        if groups[b] != component:
            reasons.append("ENDPOINTS_IN_DIFFERENT_COMPONENTS")
        if component.status not in ("reserved", "development") or component.reasons:
            reasons.append("COMPONENT_NOT_POLICY_ELIGIBLE_SPLIT")
        eligible = not reasons
        if eligible:
            contributing[component.status].add(component.membership_sha256)
            edges.append(
                SuccessorEdge(
                    family="WZDX",
                    component=component.membership_sha256,
                    parent_key=ka,
                    child_key=kb,
                )
            )
        pair_rows.append(
            {
                "pair_id": token("real-wzdx-pair-vkeys-v1", ka, kb),
                "parent_record_id": a,
                "child_record_id": b,
                "component": component.membership_sha256,
                "component_status": component.status,
                "eligible_current_group_bound_pair": eligible,
                "exclusions": sorted(set(reasons)),
            }
        )
    sequences = select_structural_sequences(edges)
    if digest(LEDGER) != head or any(digest(Path(p)) != pin for p, pin in materials.items()):
        raise ValueError("Concurrent mutation or changed inputs before coverage publication")
    save("group_bound_pair_rows.json", pair_rows)
    save(
        "bound_sequence_paths.json",
        {
            "source": "WZDX",
            "selection": [s.model_dump(mode="json") for s in sequences],
            "receipt_policy_current_membership_binding_verified": True,
            "qualifying_sequence_count_after_wrapper_binding": len(sequences),
            "limits": "Structural selector alone gives no credit; this wrapper binds its eligible "
            "successor edges to real receipt/policy/current groups. No complete-history claim.",
        },
    )
    accepted = sum(bool(row["eligible_current_group_bound_pair"]) for row in pair_rows)
    save(
        "coverage_checkpoint.json",
        {
            "status": "FIVE_REAL_WZDX_OBSERVATIONS_CURRENT_GROUP_BOUND_COVERAGE",
            "captures": 5,
            "local_policy_eligible_pairs": local_pairs,
            "eligible_current_group_bound_pairs": accepted,
            "quarantined_local_pairs": local_pairs - accepted,
            "development_contributing_groups": len(contributing["development"]),
            "reserved_contributing_groups": len(contributing["reserved"]),
            "qualifying_three_version_sequences": len(sequences),
            "candidate_dispositions": dict(
                Counter(c.disposition for c in inventory.wzdx.candidates)
            ),
            "snapshot_issue_counts": [len(s.issues) for s in inventory.wzdx.snapshots],
            "snapshot_context_gap_counts": [len(s.context_gaps) for s in inventory.wzdx.snapshots],
            "shortfalls": {
                "pairs": max(0, 50 - accepted),
                "development_groups": max(0, 10 - len(contributing["development"])),
                "reserved_groups": max(0, 10 - len(contributing["reserved"])),
                "sequences": max(0, 3 - len(sequences)),
            },
            "registered_index": index,
            "registry_snapshot_sha256": head,
            "source_inventory_reproduced_exactly_in_memory": True,
            "global_cross_source_equivalence": "NOT_COMPLETE; counts are not independent trials",
            "reference_labels_or_model_claim_calls": 0,
            "source_meaning_inspected": False,
            "proof_paths_hashes": materials,
            "pair_identity": "Whole five-observation inventory uses ordered frozen version "
            "keys; do not add historical pair-ID counts to this total",
        },
    )
    print(f"PASS: current WZDx coverage {accepted} pairs, {len(sequences)} qualifying sequences.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--intake-audit-sha256", required=True)
    args = parser.parse_args()
    try:
        main(args.intake_audit_sha256)
    except Exception as exc:
        save("failure.json", {"type": type(exc).__name__, "detail": str(exc)})
        raise
