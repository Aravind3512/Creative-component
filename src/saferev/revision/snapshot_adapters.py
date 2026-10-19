"""Authored GTFS/WZDx snapshot policies projected into read-only candidate chains."""

from collections.abc import Sequence
from typing import Literal

from saferev.claim_contract import ContractModel, SourceContext, SourceIdentity, SourceReference
from saferev.gtfs_policy import GtfsInspection, GtfsSource, inspect_gtfs
from saferev.research_contract import digest
from saferev.revision.chains import ChainInput, ChainInspection, inspect_chain
from saferev.wzdx_policy import WzdxInspection, WzdxSource, inspect_wzdx


class AuthoredSnapshotChain(ContractModel):
    version: Literal["authored-snapshot-chain-v1"] = "authored-snapshot-chain-v1"
    material_kind: Literal["AUTHORED_FIXTURE"] = "AUTHORED_FIXTURE"
    policy: GtfsInspection | WzdxInspection
    chain: ChainInspection | None
    namespaces: dict[str, str]
    withheld: list[str]
    semantic_status: Literal["NOT_EVALUATED"] = "NOT_EVALUATED"
    real_sequence_quota_credit: Literal[0] = 0
    execution_authorized: Literal[False] = False


def _chain(edges: list[tuple[SourceIdentity, SourceIdentity]]) -> ChainInspection | None:
    sources: dict[str, SourceIdentity] = {}
    parents: dict[str, dict[str, SourceIdentity]] = {}
    for old, new in edges:
        old_key, new_key = old.model_dump_json(), new.model_dump_json()
        sources[old_key], sources[new_key] = old, new
        parents.setdefault(new_key, {})[old_key] = old
    if not sources:
        return None
    contexts = []
    for key, source in sources.items():
        prior = list(parents.get(key, {}).values())
        contexts.append(
            SourceContext(
                relation="UPDATE" if prior else "OTHER",
                current_source=source,
                header_only=False,
                declared_predecessors=[
                    SourceReference(**p.model_dump(), identity_reason=None) for p in prior
                ],
                available_direct_predecessors=prior,
                missing_direct_predecessors=[],
                missing_older_predecessors=[],
                older_context_status="UNKNOWN",
                context_reason="Source-policy observation candidate; no complete ancestry claim",
            )
        )
    return inspect_chain(ChainInput(contexts=contexts))


def _unique(identities: list[SourceIdentity]) -> SourceIdentity | None:
    distinct = {s.model_dump_json(): s for s in identities}
    return next(iter(distinct.values())) if len(distinct) == 1 else None


def inspect_authored_gtfs(sources: Sequence[GtfsSource]) -> AuthoredSnapshotChain:
    if len(sources) > 500 or sum(len(s.data) for s in sources) > 50_000_000:
        raise ValueError("Authored GTFS input bound exceeded")
    checked = [GtfsSource.model_validate(s.model_dump()) for s in sources]
    if any(not s.context.stream_id.startswith("AUTHORED-") for s in checked):
        raise ValueError("This adapter requires explicit AUTHORED- source streams")
    policy = inspect_gtfs(checked)
    edges, namespaces, withheld = [], {}, []
    for index, candidate in enumerate(policy.candidates):
        if not candidate.source_order_eligible or candidate.issues:
            withheld.append(f"candidate[{index}]:{candidate.kind}")
            continue
        provider = "gtfs-policy:" + digest(candidate.namespace)
        namespaces[provider] = candidate.namespace
        ends = []
        for capture, content in (
            (candidate.parent_snapshot, candidate.parent_content),
            (candidate.child_snapshot, candidate.child_content),
        ):
            matches = [
                SourceIdentity(
                    family="GTFS_RT",
                    provider_id=provider,
                    message_id=candidate.entity_id,
                    version_id=s.source_timestamp.isoformat(),
                    raw_sha256=s.observed_sha256,
                )
                for s in policy.snapshots
                if s.observed_sha256 == capture
                and s.source_timestamp is not None
                and any(
                    e.entity_id == candidate.entity_id and e.content_sha256 == content
                    for e in s.entities
                )
            ]
            ends.append(_unique(matches))
        old, new = ends
        if old is None or new is None or old == new:
            withheld.append(f"candidate[{index}]:AMBIGUOUS_OR_MISSING_ENDPOINT")
        else:
            edges.append((old, new))
    return AuthoredSnapshotChain(
        policy=policy,
        chain=_chain(edges),
        namespaces=namespaces,
        withheld=withheld,
    )


def inspect_authored_wzdx(sources: Sequence[WzdxSource]) -> AuthoredSnapshotChain:
    if len(sources) > 500 or sum(len(s.data) for s in sources) > 50_000_000:
        raise ValueError("Authored WZDx input bound exceeded")
    checked = [WzdxSource.model_validate(s.model_dump()) for s in sources]
    if any(not s.context.stream_id.startswith("AUTHORED-") for s in checked):
        raise ValueError("This adapter requires explicit AUTHORED- source streams")
    policy = inspect_wzdx(checked)
    edges, namespaces, withheld = [], {}, []
    for index, candidate in enumerate(policy.candidates):
        if not candidate.source_order_eligible or candidate.issues:
            withheld.append(f"candidate[{index}]:{candidate.disposition}")
            continue
        provider = "wzdx-policy:" + digest(candidate.namespace)
        namespaces[provider] = candidate.namespace
        ends = []
        for capture, content in (
            (candidate.parent_snapshot, candidate.parent_feature),
            (candidate.child_snapshot, candidate.child_feature),
        ):
            matches = [
                SourceIdentity(
                    family="WZDX",
                    provider_id=provider,
                    message_id=candidate.event_id,
                    version_id=f.event_update.isoformat(),
                    raw_sha256=s.observed_sha256,
                )
                for s in policy.snapshots
                if s.observed_sha256 == capture
                for f in s.features
                if f.event_id == candidate.event_id
                and f.content_sha256 == content
                and f.event_update is not None
            ]
            ends.append(_unique(matches))
        old, new = ends
        if old is None or new is None or old == new:
            withheld.append(f"candidate[{index}]:AMBIGUOUS_OR_MISSING_ENDPOINT")
        else:
            edges.append((old, new))
    return AuthoredSnapshotChain(
        policy=policy,
        chain=_chain(edges),
        namespaces=namespaces,
        withheld=withheld,
    )
