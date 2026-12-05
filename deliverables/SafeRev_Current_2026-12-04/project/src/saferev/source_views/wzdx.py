"""One-feature WZDx projection; no file delivery, registry access or model authority.

The caller must separately authorize reading parent bytes. This deterministic
transformation does not bypass protected aggregate admission or validate semantics.
"""

import hashlib
import json
from pathlib import Path
from typing import Literal

from pydantic import Field, StrictBytes, StrictInt

from saferev import research_contract, research_model
from saferev.claim_contract import Checksum, ContractModel, Identifier
from saferev.research_contract import canonical, digest
from saferev.research_model import parse_json


class WzdxViewBinding(ContractModel):
    parent_sha256: Checksum
    feature_index: StrictInt = Field(ge=0, le=9999)
    feature_sha256: Checksum
    event_id: Identifier
    data_source_id: Identifier
    publisher: Identifier
    source_organization: Identifier


class WzdxFeatureView(ContractModel):
    version: Literal["wzdx-feature-view-v1"] = "wzdx-feature-view-v1"
    binding: WzdxViewBinding
    context_policy: Literal["publisher-version-clock-selected-origin-v1"] = (
        "publisher-version-clock-selected-origin-v1"
    )
    transformation_sha256: Checksum
    derived_sha256: Checksum
    data: StrictBytes = Field(max_length=2_000_000)
    disclosed_features: Literal[1] = 1
    admission_status: Literal["NOT_ADMITTED"] = "NOT_ADMITTED"
    execution_authorized: Literal[False] = False


def feature_sha256(value: object) -> str:
    """Match the existing registered feature identity encoding, including ASCII escapes."""
    return hashlib.sha256(
        json.dumps(
            value, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False
        ).encode()
    ).hexdigest()


def transformation_sha256() -> str:
    return digest(
        {
            "projector": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            "parser": hashlib.sha256(Path(research_model.__file__).read_bytes()).hexdigest(),
            "canonical": hashlib.sha256(Path(research_contract.__file__).read_bytes()).hexdigest(),
        }
    )


def project_wzdx_feature(parent: bytes, binding: WzdxViewBinding) -> WzdxFeatureView:
    """Emit selected complete feature and allowlisted context; unknown fields stay in parent."""
    checked = WzdxViewBinding.model_validate(binding)
    if not isinstance(parent, bytes) or len(parent) > 20_000_000:
        raise ValueError("Parent bytes exceed projection bound")
    if hashlib.sha256(parent).hexdigest() != checked.parent_sha256:
        raise ValueError("Parent capture hash mismatch")
    value = parse_json(parent.decode("utf-8"))
    if not isinstance(value, dict) or value.get("type") != "FeatureCollection":
        raise ValueError("Expected WZDx FeatureCollection")
    header, features = value.get("road_event_feed_info"), value.get("features")
    if not isinstance(header, dict) or not isinstance(features, list) or len(features) > 10000:
        raise ValueError("Invalid bounded WZDx envelope")
    if header.get("version") != "4.0" or header.get("publisher") != checked.publisher:
        raise ValueError("Version or publisher binding mismatch")
    if checked.feature_index >= len(features):
        raise ValueError("Selected feature index outside parent")
    feature = features[checked.feature_index]
    if not isinstance(feature, dict) or feature.get("type") != "Feature":
        raise ValueError("Selected value is not a Feature")
    if feature_sha256(feature) != checked.feature_sha256 or feature.get("id") != checked.event_id:
        raise ValueError("Selected feature hash or event identity mismatch")
    properties = feature.get("properties")
    core = properties.get("core_details") if isinstance(properties, dict) else None
    if not isinstance(core, dict) or core.get("data_source_id") != checked.data_source_id:
        raise ValueError("Selected feature origin mismatch")
    sources = header.get("data_sources")
    if not isinstance(sources, list) or not 1 <= len(sources) <= 1000:
        raise ValueError("Invalid bounded origin context")
    selected = [
        s
        for s in sources
        if isinstance(s, dict) and s.get("data_source_id") == checked.data_source_id
    ]
    if len(selected) != 1 or selected[0].get("organization_name") != checked.source_organization:
        raise ValueError("Ambiguous or mismatched selected origin context")
    if not isinstance(header.get("update_date"), str) or not header["update_date"]:
        raise ValueError("Missing publisher clock; no inferred context")
    derived = canonical(
        {
            "type": "FeatureCollection",
            "road_event_feed_info": {
                "publisher": checked.publisher,
                "version": "4.0",
                "update_date": header["update_date"],
                "data_sources": [
                    {
                        "data_source_id": checked.data_source_id,
                        "organization_name": checked.source_organization,
                    }
                ],
            },
            "features": [feature],
        }
    )
    return WzdxFeatureView(
        binding=checked,
        transformation_sha256=transformation_sha256(),
        derived_sha256=hashlib.sha256(derived).hexdigest(),
        data=derived,
    )


def verify_wzdx_feature_view(parent: bytes, view: WzdxFeatureView) -> WzdxFeatureView:
    """Reject unchecked copies/tampering by recomputing exact pinned projection."""
    checked = WzdxFeatureView.model_validate(view)
    expected = project_wzdx_feature(parent, checked.binding)
    if checked != expected:
        raise ValueError("Derived view, context, transformation or output hash differs")
    return checked
