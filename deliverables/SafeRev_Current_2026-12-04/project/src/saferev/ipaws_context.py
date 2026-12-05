"""Explicit conditional IPAWS field checks; unknown dissemination stays unknown.

No broadcaster defaults, incident truth, completeness or signature authentication
is inferred from a profile flag. Source context provenance is required for assertions.
"""

import re
from typing import Literal
from xml.etree import ElementTree as ET

from pydantic import BaseModel, ConfigDict, Field, model_validator

from saferev.cap_policy import NS, CapSource, Text
from saferev.cap_validation import CapFieldValidation, FieldIssue, validate_cap_fields
from saferev.source_schema import SchemaResult, validate_cap_schema


class IpawsUseContext(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    channels: tuple[Literal["EAS", "CMAS", "HazCollect", "OTHER"], ...] | None = None
    gubernatorial_must_carry: bool | None = None
    expected_originator_same_code: Text | None = None
    source_context_provenance: Text | None = None

    @model_validator(mode="after")
    def assertions_need_provenance(self) -> "IpawsUseContext":
        if (
            self.channels is not None
            or self.gubernatorial_must_carry is not None
            or self.expected_originator_same_code is not None
        ) and self.source_context_provenance is None:
            raise ValueError("Conditional profile assertions need source-only context provenance")
        if self.channels is not None and (
            not self.channels or len(set(self.channels)) != len(self.channels)
        ):
            raise ValueError("Known dissemination channels must be nonempty and unique")
        return self


class IpawsContextCheck(BaseModel):
    model_config = ConfigDict(extra="forbid")
    fields: CapFieldValidation
    syntax: SchemaResult
    use_context: IpawsUseContext
    issues: list[FieldIssue] = Field(default_factory=list)
    unresolved: list[str] = Field(default_factory=list)
    semantic_conformance: Literal["NOT_VERIFIED"] = "NOT_VERIFIED"
    authentication: Literal["NOT_AUTHENTICATED"] = "NOT_AUTHENTICATED"


def _pairs(info: ET.Element, name: str) -> list[tuple[str, str]]:
    result: list[tuple[str, str]] = []
    for value in info.findall(f"{{{NS}}}{name}"):
        key = value.find(f"{{{NS}}}valueName")
        text = value.find(f"{{{NS}}}value")
        result.append(
            ("" if key is None else key.text or "", "" if text is None else text.text or "")
        )
    return result


def check_ipaws_context(
    source: CapSource, context: IpawsUseContext | None = None
) -> IpawsContextCheck:
    checked = CapSource.model_validate(source.model_dump())
    use = (
        IpawsUseContext()
        if context is None
        else IpawsUseContext.model_validate(context.model_dump())
    )
    fields = validate_cap_fields(checked)
    syntax = validate_cap_schema(checked)
    result = IpawsContextCheck(fields=fields, syntax=syntax, use_context=use)
    if syntax.status != "VALID_SYNTAX" or fields.decoded.record is None:
        result.unresolved.append("SOURCE_SYNTAX_UNAVAILABLE")
        return result
    if not fields.declared_ipaws:
        result.unresolved.append("IPAWS_PROFILE_NOT_DECLARED")
        return result
    record = fields.decoded.record
    if record.message_type in ("Update", "Cancel"):
        result.unresolved.append("ALL_RELATED_UNEXPIRED_MESSAGES_COMPLETENESS_UNVERIFIED")
    result.unresolved.append("SINGLE_INCIDENT_AND_IMMEDIATE_PUBLIC_RELEASE_SEMANTICS_UNVERIFIED")
    if use.channels is None:
        result.unresolved.append("DISSEMINATION_CHANNELS_UNKNOWN")
    if use.gubernatorial_must_carry is None:
        result.unresolved.append("GUBERNATORIAL_MUST_CARRY_CONTEXT_UNKNOWN")
    root = ET.fromstring(checked.data)  # bounded, entity-free decoder already accepted
    for index, info in enumerate(root.findall(f"{{{NS}}}info"), 1):
        path = f"alert/info[{index}]"
        events = _pairs(info, "eventCode")
        params = _pairs(info, "parameter")
        channels = set(use.channels or ())
        if channels & {"EAS", "CMAS", "HazCollect"}:
            same = [v for k, v in events if k == "SAME"]
            if len(same) != 1 or re.fullmatch(r"[A-Z]{3}", same[0]) is None:
                result.issues.append(
                    FieldIssue(path=path, reason="SINGLE_SAME_THREE_LETTER_EVENT_REQUIRED")
                )
        if channels & {"EAS", "HazCollect"}:
            origins = [v for k, v in params if k == "EAS-ORG"]
            if not origins or any(re.fullmatch(r"[A-Z]{3}", v) is None for v in origins):
                result.issues.append(
                    FieldIssue(path=path, reason="SAME_ORIGINATOR_PARAMETER_REQUIRED")
                )
            elif use.expected_originator_same_code is None:
                result.unresolved.append(f"{path}/SAME_ORIGINATOR_CORRESPONDENCE_UNVERIFIED")
            elif any(v != use.expected_originator_same_code for v in origins):
                result.issues.append(
                    FieldIssue(path=path, reason="ORIGINATOR_CODE_CONTEXT_MISMATCH")
                )
        if use.gubernatorial_must_carry:
            values = [v for k, v in params if k == "EAS-Must-Carry"]
            if "TRUE" not in values or any(v != "TRUE" for v in values):
                result.issues.append(
                    FieldIssue(path=path, reason="GUBERNATORIAL_TRUE_PARAMETER_REQUIRED")
                )
        for name, value in params:
            if name == "CMAMtext":
                if len(value) > 90:
                    result.issues.append(
                        FieldIssue(path=path, reason="CMAMTEXT_EXCEEDS_90_CHARACTERS")
                    )
                result.unresolved.append(f"{path}/CMAMTEXT_ENGLISH_SEMANTICS_UNVERIFIED")
        for resource in info.findall(f"{{{NS}}}resource"):
            desc = resource.find(f"{{{NS}}}resourceDesc")
            mime = resource.find(f"{{{NS}}}mimeType")
            if desc is not None and desc.text == "EAS Broadcast Content":
                if mime is None or mime.text not in {
                    "audio/x-ipaws-audio",
                    "audio/x-ipaws-streaming-audio",
                    "video/x-ipaws-video",
                    "video/x-ipaws-streaming-video",
                }:
                    result.issues.append(
                        FieldIssue(path=path, reason="IPAWS_BROADCAST_MIME_REQUIRED")
                    )
                result.unresolved.append(f"{path}/BROADCAST_TEXT_AGREEMENT_UNVERIFIED")
    result.unresolved = sorted(set(result.unresolved))
    return result
