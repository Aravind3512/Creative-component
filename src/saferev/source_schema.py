"""Pinned offline CAP XSD and WZDx 4.0 JSON Schema checks.

Syntax validity is distinct from authentication, semantic truth, protocol context
and quota eligibility. External schema hints/unknown references never cause requests.
"""

import hashlib
import json
from functools import lru_cache
from itertools import islice
from pathlib import Path
from typing import Literal

import xmlschema
from jsonschema import Draft7Validator
from pydantic import BaseModel, ConfigDict, Field
from referencing import Registry, Resource
from referencing.jsonschema import Schema

from saferev.cap_policy import CapDecode, CapSource, decode_cap
from saferev.wzdx_policy import WzdxSnapshot, WzdxSource, decode_wzdx

ASSETS = Path(__file__).parent / "specs"
MANIFEST_SHA256 = "41b21561b34ddefeff28e38429cda20db84824bfcd54badf07386de928548746"
MAX_ERRORS = 1000


class SchemaAsset(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    path: str
    source_path: str
    sha256: str = Field(pattern=r"^[0-9a-f]{64}$")
    family: Literal["CAP", "WZDX"]
    schema_id: str


class AssetManifest(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    version: Literal["source-schema-assets-v1"]
    files: list[SchemaAsset]
    resolution: str
    CAP_signature: str
    WZDX_release: str


class SchemaIssue(BaseModel):
    path: str
    reason: str


class SchemaResult(BaseModel):
    model_config = ConfigDict(extra="forbid")
    family: Literal["CAP", "WZDX"]
    raw_sha256: str
    status: Literal["VALID_SYNTAX", "INVALID_SYNTAX", "NOT_RUN"] = "NOT_RUN"
    complete_error_inventory: bool = True
    issues: list[SchemaIssue] = Field(default_factory=list)
    cap: CapDecode | None = None
    wzdx: WzdxSnapshot | None = None
    authentication: Literal["NOT_AUTHENTICATED"] = "NOT_AUTHENTICATED"
    benchmark_eligibility: Literal["NOT_ASSESSED"] = "NOT_ASSESSED"
    schema_manifest_sha256: str = MANIFEST_SHA256


def _assets() -> list[tuple[SchemaAsset, bytes]]:
    path = ASSETS / "manifest.json"
    if path.is_symlink():
        raise ValueError("Schema manifest must not be a symlink")
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != MANIFEST_SHA256:
        raise ValueError("Pinned schema manifest changed")
    manifest = AssetManifest.model_validate_json(data)
    result: list[tuple[SchemaAsset, bytes]] = []
    for asset in manifest.files:
        location = ASSETS / asset.path
        if location.is_symlink() or not location.resolve().is_relative_to(ASSETS.resolve()):
            raise ValueError("Schema asset escaped packaged directory")
        content = location.read_bytes()
        if hashlib.sha256(content).hexdigest() != asset.sha256:
            raise ValueError("Pinned schema asset changed")
        result.append((asset, content))
    return result


@lru_cache(maxsize=1)
def _cap_schema(data: bytes) -> xmlschema.XMLSchema:
    return xmlschema.XMLSchema(data, allow="none", defuse="always", use_fallback=False)


def validate_cap_schema(source: CapSource) -> SchemaResult:
    checked = CapSource.model_validate(source.model_dump())
    decoded = decode_cap(checked.data, checked.context)
    result = SchemaResult(family="CAP", raw_sha256=decoded.observed_sha256, cap=decoded)
    if decoded.record is None:
        result.issues.append(SchemaIssue(path="", reason="BOUNDED_CAP_DECODER_REJECTED_INPUT"))
        return result
    data = next(data for asset, data in _assets() if asset.family == "CAP")
    schema = _cap_schema(data)
    resource = xmlschema.XMLResource(
        checked.data, allow="none", defuse="always", block=["url", "file"]
    )
    errors = list(
        islice(
            schema.iter_errors(resource, use_defaults=False, use_location_hints=False),
            MAX_ERRORS + 1,
        )
    )
    result.complete_error_inventory = len(errors) <= MAX_ERRORS
    result.issues = [
        SchemaIssue(path=error.path or "", reason=error.reason or "XSD validation failed")
        for error in errors[:MAX_ERRORS]
    ]
    result.status = "INVALID_SYNTAX" if errors else "VALID_SYNTAX"
    return result


def _json_schema(data: bytes) -> Schema:
    parsed: object = json.loads(data)
    if not isinstance(parsed, (dict, bool)):
        raise ValueError("Bundled schema must be a JSON object or boolean")
    return parsed


def _wzdx_validator() -> Draft7Validator:
    resources = [
        (asset.schema_id, Resource.from_contents(_json_schema(data)))
        for asset, data in _assets()
        if asset.family == "WZDX"
    ]
    registry: Registry[Schema] = Registry().with_resources(resources)
    root = registry.contents(
        "https://raw.githubusercontent.com/usdot-jpo-ode/wzdx/main/schemas/4.0/WZDxFeed.json"
    )
    # No retrieval callback: an unbundled URI raises instead of fetching remotely.
    return Draft7Validator(root, registry=registry, format_checker=Draft7Validator.FORMAT_CHECKER)


def validate_wzdx_schema(source: WzdxSource) -> SchemaResult:
    checked = WzdxSource.model_validate(source.model_dump())
    decoded = decode_wzdx(checked)
    result = SchemaResult(family="WZDX", raw_sha256=decoded.observed_sha256, wzdx=decoded)
    if decoded.raw_envelope is None or decoded.declared_version != "4.0":
        result.issues.append(SchemaIssue(path="", reason="WZDX_ENVELOPE_OR_VERSION_UNSUPPORTED"))
        return result
    validator = _wzdx_validator()
    errors = list(islice(validator.iter_errors(decoded.raw_envelope), MAX_ERRORS + 1))
    result.complete_error_inventory = len(errors) <= MAX_ERRORS
    result.issues = [
        SchemaIssue(path="/" + "/".join(map(str, error.absolute_path)), reason=error.message)
        for error in errors[:MAX_ERRORS]
    ]
    result.status = "INVALID_SYNTAX" if errors else "VALID_SYNTAX"
    return result
