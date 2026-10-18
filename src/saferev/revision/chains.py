"""Inspect supplied contexts, never infer chronology or semantic eligibility."""

from collections import defaultdict
from typing import Literal

from pydantic import Field

from saferev.claim_contract import ContractModel, SourceContext, SourceIdentity

IssueCode = Literal[
    "MISSING_DIRECT_CONTEXT",
    "OLDER_CONTEXT_GAP",
    "OLDER_CONTEXT_UNKNOWN",
    "PREDECESSOR_CONTEXT_ABSENT",
    "CONFLICTING_VERSION_BYTES",
    "NAMESPACE_MISMATCH",
    "BRANCH",
    "MERGE",
]


class ChainInput(ContractModel):
    contexts: list[SourceContext] = Field(min_length=1, max_length=500)


class CandidateLink(ContractModel):
    parent: SourceIdentity
    child: SourceIdentity
    status: Literal["SUPPLIED_CANDIDATE"] = "SUPPLIED_CANDIDATE"


class ChainIssue(ContractModel):
    source: SourceIdentity
    code: IssueCode


class ChainInspection(ContractModel):
    version: Literal["source-chain-inspection-v1"] = "source-chain-inspection-v1"
    contexts: list[SourceContext]
    links: list[CandidateLink]
    issues: list[ChainIssue]
    has_cycle: bool
    semantic_status: Literal["NOT_EVALUATED"] = "NOT_EVALUATED"
    real_sequence_quota_credit: Literal[0] = 0
    execution_authorized: Literal[False] = False


def inspect_chain(request: ChainInput) -> ChainInspection:
    """Revalidate contexts and retain gaps; no source, database or network access."""
    request = ChainInput.model_validate(request)
    if sum(len(c.declared_predecessors) for c in request.contexts) > 10_000:
        raise ValueError("Chain predecessor bound exceeded; no silent truncation")
    contexts = {c.current_source.model_dump_json(): c for c in request.contexts}
    if len(contexts) != len(request.contexts):
        raise ValueError("Duplicate context source identity; do not merge assertions")
    logical: dict[tuple[str, str, str, str], set[str]] = defaultdict(set)
    for context in request.contexts:
        for source in [context.current_source, *context.available_direct_predecessors]:
            logical_key = (source.family, source.provider_id, source.message_id, source.version_id)
            logical[logical_key].add(source.raw_sha256)
    issues: dict[tuple[str, str], ChainIssue] = {}

    def issue(source: SourceIdentity, code: IssueCode) -> None:
        issues[(source.model_dump_json(), code)] = ChainIssue(source=source, code=code)

    links: dict[tuple[str, str], CandidateLink] = {}
    for context in request.contexts:
        child = context.current_source
        child_key = child.model_dump_json()
        if context.missing_direct_predecessors:
            issue(child, "MISSING_DIRECT_CONTEXT")
        if context.older_context_status == "GAPS":
            issue(child, "OLDER_CONTEXT_GAP")
        elif context.older_context_status == "UNKNOWN":
            issue(child, "OLDER_CONTEXT_UNKNOWN")
        for source in [child, *context.available_direct_predecessors]:
            logical_key = (source.family, source.provider_id, source.message_id, source.version_id)
            if len(logical[logical_key]) > 1:
                issue(source, "CONFLICTING_VERSION_BYTES")
        for parent in context.available_direct_predecessors:
            if (parent.family, parent.provider_id) != (child.family, child.provider_id):
                issue(child, "NAMESPACE_MISMATCH")
                continue
            parent_key = parent.model_dump_json()
            if parent_key not in contexts:
                issue(parent, "PREDECESSOR_CONTEXT_ABSENT")
            links[(parent_key, child_key)] = CandidateLink(parent=parent, child=child)
    outgoing: dict[str, set[str]] = defaultdict(set)
    incoming: dict[str, set[str]] = defaultdict(set)
    identities = {key: c.current_source for key, c in contexts.items()}
    for (parent_id, child_id), link in links.items():
        outgoing[parent_id].add(child_id)
        incoming[child_id].add(parent_id)
        identities[parent_id] = link.parent
    for vertex_id, children in outgoing.items():
        if len(children) > 1:
            issue(identities[vertex_id], "BRANCH")
    for vertex_id, parents in incoming.items():
        if len(parents) > 1:
            issue(identities[vertex_id], "MERGE")
    remaining = {key: len(incoming[key]) for key in identities}
    ready = [key for key, degree in remaining.items() if degree == 0]
    visited = 0
    while ready:
        vertex_id = ready.pop()
        visited += 1
        for successor_id in outgoing[vertex_id]:
            remaining[successor_id] -= 1
            if remaining[successor_id] == 0:
                ready.append(successor_id)
    return ChainInspection(
        contexts=[contexts[key] for key in sorted(contexts)],
        links=[links[key] for key in sorted(links)],
        issues=[issues[key] for key in sorted(issues)],
        has_cycle=visited != len(identities),
    )
