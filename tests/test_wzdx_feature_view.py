"""Authored mixed-envelope isolation and binding checks; no real admission evidence."""

import copy
import hashlib
import json

import pytest
from test_wzdx_policy import envelope, source

from saferev.source_views.wzdx import (
    WzdxViewBinding,
    feature_sha256,
    project_wzdx_feature,
    verify_wzdx_feature_view,
)
from saferev.wzdx_policy import decode_wzdx


def mixed():
    e = envelope()
    sibling = copy.deepcopy(e["features"][0])
    sibling["id"] = "PROTECTED-SIBLING-IDENTITY"
    sibling["properties"]["core_details"]["description"] = "PROTECTED-SIBLING-CONTENT"
    sibling["properties"]["core_details"]["data_source_id"] = "PROTECTED-ORIGIN"
    e["features"].append(sibling)
    e["road_event_feed_info"]["data_sources"].append(
        {"data_source_id": "PROTECTED-ORIGIN", "organization_name": "PROTECTED-ORGANIZATION"}
    )
    e["road_event_feed_info"]["extra"] = "PROTECTED-HEADER-EXTRA"
    e["road_event_feed_info"]["data_sources"][0]["description"] = "UNNEEDED-ORIGIN-EXTRA"
    return e


def inputs(e=None):
    e = e or mixed()
    parent = json.dumps(e).encode()
    binding = WzdxViewBinding(
        parent_sha256=hashlib.sha256(parent).hexdigest(),
        feature_index=0,
        feature_sha256=feature_sha256(e["features"][0]),
        event_id="event",
        data_source_id="source",
        publisher="fixture publisher",
        source_organization="fixture organization",
    )
    return parent, binding


def test_selected_feature_and_necessary_context_survive_without_siblings():
    e = mixed()
    parent, binding = inputs(e)
    view = project_wzdx_feature(parent, binding)
    result = json.loads(view.data)
    assert result["features"] == [e["features"][0]]
    assert result["features"][0]["geometry"] == e["features"][0]["geometry"]
    assert result["features"][0]["properties"]["end_date_accuracy"] == "estimated"
    assert b"PROTECTED" not in view.data and b"UNNEEDED" not in view.data
    assert len(result["road_event_feed_info"]["data_sources"]) == 1
    assert view.admission_status == "NOT_ADMITTED" and view.execution_authorized is False
    assert verify_wzdx_feature_view(parent, view) == view
    # Existing policy still validates the selected feature/context without dropping geometry.
    snapshot = decode_wzdx(source(result))
    assert not snapshot.issues and not snapshot.context_gaps
    assert snapshot.features[0].raw_feature == e["features"][0]


@pytest.mark.parametrize(
    "field,value",
    [
        ("parent_sha256", "f" * 64),
        ("feature_sha256", "f" * 64),
        ("feature_index", 1),
        ("event_id", "wrong"),
        ("publisher", "wrong"),
        ("data_source_id", "wrong"),
        ("source_organization", "wrong"),
    ],
)
def test_binding_substitution_is_rejected(field, value):
    parent, binding = inputs()
    with pytest.raises(ValueError):
        project_wzdx_feature(parent, binding.model_copy(update={field: value}))


@pytest.mark.parametrize(
    "field,value",
    [
        ("data", b"{}"),
        ("derived_sha256", "f" * 64),
        ("transformation_sha256", "f" * 64),
        ("execution_authorized", True),
    ],
)
def test_unchecked_view_tamper_is_rejected(field, value):
    parent, binding = inputs()
    view = project_wzdx_feature(parent, binding)
    with pytest.raises(ValueError):
        verify_wzdx_feature_view(parent, view.model_copy(update={field: value}))


def test_duplicate_origin_missing_clock_and_duplicate_json_key_fail_closed():
    for variant in ("origin", "clock", "version"):
        e = mixed()
        if variant == "origin":
            e["road_event_feed_info"]["data_sources"].append(
                copy.deepcopy(e["road_event_feed_info"]["data_sources"][0])
            )
        elif variant == "clock":
            del e["road_event_feed_info"]["update_date"]
        else:
            e["road_event_feed_info"]["version"] = "4.2"
        parent, binding = inputs(e)
        with pytest.raises(ValueError):
            project_wzdx_feature(parent, binding)
    parent, binding = inputs()
    bad = parent[:-1] + b',"type":"FeatureCollection"}'
    binding.parent_sha256 = hashlib.sha256(bad).hexdigest()
    with pytest.raises(ValueError, match="Duplicate JSON key"):
        project_wzdx_feature(bad, binding)
