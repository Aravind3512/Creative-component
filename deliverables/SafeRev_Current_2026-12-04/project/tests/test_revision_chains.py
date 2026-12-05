"""Authored metadata cannot grant source-chain semantics or coverage credit."""

import pytest

from saferev.claim_contract import SourceContext, SourceIdentity
from saferev.revision.chains import ChainInput, inspect_chain


def source(version, *, family="WZDX", provider="authored", checksum=None):
    return SourceIdentity(
        family=family,
        provider_id=provider,
        message_id="authored-event",
        version_id=str(version),
        raw_sha256=checksum or f"{version:064x}",
    )


def context(current, *parents, missing=False, unknown=False):
    references = [dict(p.model_dump(), identity_reason=None) for p in parents]
    return SourceContext(
        relation="UPDATE" if parents else "NEW_ALERT",
        current_source=current,
        header_only=False,
        declared_predecessors=references,
        available_direct_predecessors=[] if missing else list(parents),
        missing_direct_predecessors=references if missing else [],
        missing_older_predecessors=[],
        older_context_status="UNKNOWN" if unknown else "COMPLETE",
        context_reason="Authored older context unknown" if unknown else None,
    )


@pytest.mark.parametrize("family", ["NWS", "IPAWS", "GTFS_RT", "WZDX"])
def test_three_supplied_versions_keep_explicit_direction_and_no_credit(family):
    a, b, c = [source(v, family=family) for v in (9, 3, 1)]
    request = ChainInput(contexts=[context(c, b), context(a), context(b, a)])
    result = inspect_chain(request)
    assert [(link.parent.version_id, link.child.version_id) for link in result.links] == [
        ("3", "1"),
        ("9", "3"),
    ]
    assert not result.issues and not result.has_cycle
    assert result.real_sequence_quota_credit == 0 and result.execution_authorized is False
    assert result.semantic_status == "NOT_EVALUATED"
    assert inspect_chain(ChainInput(contexts=list(reversed(request.contexts)))) == result


def test_missing_claim_stays_missing_even_when_parent_is_in_batch():
    a, b = source(1), source(2)
    result = inspect_chain(ChainInput(contexts=[context(a), context(b, a, missing=True)]))
    assert not result.links
    assert [i.code for i in result.issues] == ["MISSING_DIRECT_CONTEXT"]


def test_unknown_ancestry_and_parent_without_context_are_separate():
    result = inspect_chain(ChainInput(contexts=[context(source(2), source(1), unknown=True)]))
    assert {i.code for i in result.issues} == {
        "OLDER_CONTEXT_UNKNOWN",
        "PREDECESSOR_CONTEXT_ABSENT",
    }
    assert len(result.links) == 1


def test_cycle_is_reported_without_pruning_links():
    a, b = source(1), source(2)
    result = inspect_chain(ChainInput(contexts=[context(a, b), context(b, a)]))
    assert result.has_cycle and len(result.links) == 2


def test_branch_and_merge_are_not_silently_selected_as_one_chain():
    a, b, c, d = [source(v) for v in range(1, 5)]
    result = inspect_chain(
        ChainInput(contexts=[context(a), context(b, a), context(c, a), context(d, b, c)])
    )
    assert len(result.links) == 4
    assert {i.code for i in result.issues} == {"BRANCH", "MERGE"}


def test_conflicting_bytes_remain_visible_without_deduplicating_versions():
    a = source(1)
    changed = source(1, checksum="f" * 64)
    result = inspect_chain(ChainInput(contexts=[context(a), context(changed)]))
    assert len(result.contexts) == 2
    assert len(result.issues) == 2
    assert {i.code for i in result.issues} == {"CONFLICTING_VERSION_BYTES"}


def test_cross_provider_is_not_an_accepted_candidate():
    result = inspect_chain(ChainInput(contexts=[context(source(2), source(1, provider="other"))]))
    assert not result.links and result.issues[0].code == "NAMESPACE_MISMATCH"


def test_duplicate_context_and_unchecked_copy_fail_explicitly():
    item = context(source(1))
    with pytest.raises(ValueError, match="Duplicate context"):
        inspect_chain(ChainInput(contexts=[item, item]))
    bad = item.model_copy(update={"older_context_status": "GAPS"})
    request = ChainInput(contexts=[item]).model_copy(update={"contexts": [bad]})
    with pytest.raises(ValueError):
        inspect_chain(request)


def test_empty_and_oversized_requests_fail():
    for values in ([], [context(source(1))] * 501):
        with pytest.raises(ValueError):
            ChainInput(contexts=values)


def test_older_gap_and_header_cancel_keep_original_context_without_all_clear():
    parent, child = source(1), source(2)
    value = context(child, parent).model_dump()
    value.update(
        relation="CANCEL",
        header_only=True,
        older_context_status="GAPS",
        context_reason="Authored older predecessor unavailable",
        missing_older_predecessors=[dict(source(3).model_dump(), identity_reason=None)],
    )
    supplied = SourceContext.model_validate(value)
    result = inspect_chain(ChainInput(contexts=[context(parent), supplied]))
    assert [i.code for i in result.issues] == ["OLDER_CONTEXT_GAP"]
    retained = next(c for c in result.contexts if c.current_source == child)
    assert retained == supplied and retained.header_only
    assert result.execution_authorized is False
