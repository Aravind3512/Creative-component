"""Source-free graph tests; structural paths cannot manufacture real quota credit."""

import pytest

from saferev.sequence_paths import StructuralSequence, SuccessorEdge, select_structural_sequences


def edge(a, b, component="authored", family="WZDX"):
    return SuccessorEdge(family=family, component=component, parent_key=a, child_key=b)


def test_four_versions_select_one_path_without_sliding_windows_or_all_pairs():
    edges = [edge("01", "02"), edge("02", "03"), edge("03", "04")]
    result = select_structural_sequences(edges)
    assert len(result) == 1 and result[0].ordered_version_keys == ["01", "02", "03", "04"]
    assert result[0].real_sequence_quota_credit == 0
    assert result[0].eligibility == "REQUIRES_RECEIPT_POLICY_MEMBERSHIP_BINDING"


def test_longest_path_then_lexical_tie_independent_of_input_order():
    edges = [edge("01", "03"), edge("03", "05"), edge("01", "02"), edge("02", "04")]
    assert select_structural_sequences(edges)[0].ordered_version_keys == ["01", "02", "04"]
    assert select_structural_sequences(list(reversed(edges))) == select_structural_sequences(edges)
    edges.append(edge("05", "06"))
    assert select_structural_sequences(edges)[0].ordered_version_keys == ["01", "03", "05", "06"]


def test_opaque_key_order_never_replaces_successor_direction():
    result = select_structural_sequences([edge("ff", "20"), edge("20", "01")])
    assert result[0].ordered_version_keys == ["ff", "20", "01"]


def test_multiple_paths_in_one_component_choose_only_one_and_sources_stay_separate():
    edges = [
        edge("01", "02"),
        edge("02", "03"),
        edge("11", "12"),
        edge("12", "13"),
        edge("01", "02", family="NWS"),
        edge("02", "03", family="NWS"),
    ]
    result = select_structural_sequences(edges)
    assert len(result) == 2 and all(r.ordered_version_keys == ["01", "02", "03"] for r in result)


def test_duplicate_edges_do_not_multiply_sequences_and_two_versions_are_insufficient():
    assert not select_structural_sequences([edge("01", "02"), edge("01", "02")])
    edges = [edge("01", "02"), edge("02", "03")]
    assert select_structural_sequences(edges * 3) == select_structural_sequences(edges)


@pytest.mark.parametrize(
    "edges",
    [
        [edge("01", "02"), edge("02", "01")],
        [edge("01", "02"), edge("02", "03"), edge("03", "01")],
        [edge("01", "02"), edge("02", "03"), edge("04", "05"), edge("05", "04")],
    ],
)
def test_any_cycle_is_rejected_without_selecting_a_convenient_other_path(edges):
    with pytest.raises(ValueError, match="Cyclic"):
        select_structural_sequences(edges)


def test_cross_component_duplicate_identity_rejected():
    with pytest.raises(ValueError, match="different components"):
        select_structural_sequences([edge("01", "02"), edge("02", "03", component="other")])


def test_unchecked_model_copy_cannot_bypass_self_edge_validation():
    copied = edge("01", "02").model_copy(update={"child_key": "01"})
    with pytest.raises(ValueError, match="Self relationships"):
        select_structural_sequences([copied])


def test_explicit_resource_bound_does_not_silently_drop_excess_edges():
    with pytest.raises(ValueError, match="edge bound"):
        select_structural_sequences([edge("01", "02")] * 30_001)


def test_saved_path_tampering_cannot_reuse_original_digest():
    result = select_structural_sequences([edge("01", "02"), edge("02", "03")])[0]
    values = result.model_dump()
    values["ordered_version_keys"] = ["01", "02", "04"]
    with pytest.raises(ValueError, match="digest differs"):
        StructuralSequence.model_validate(values)
