"""Authored CAP wire inputs reach chain inspection through the existing CAP policy.

Unrepresentable/conflicting declarations remain in the complete policy report;
they never become invented available parents or silently complete chains.
"""

import json
from collections.abc import Sequence
from datetime import UTC, datetime
from typing import Literal

from pydantic import Field

from saferev.cap_policy import CapInspection, CapRecord, CapSource, inspect_cap
from saferev.claim_contract import ContractModel, SourceContext, SourceIdentity, SourceReference
from saferev.revision.chains import ChainInput, ChainInspection, inspect_chain


class AuthoredCapChain(ContractModel):
    version: Literal["authored-cap-chain-v1"] = "authored-cap-chain-v1"
    material_kind: Literal["AUTHORED_FIXTURE"] = "AUTHORED_FIXTURE"
    policy: CapInspection
    chain: ChainInspection | None
    unadapted_versions: dict[str, list[str]] = Field(default_factory=dict)
    semantic_status: Literal["NOT_EVALUATED"] = "NOT_EVALUATED"
    real_sequence_quota_credit: Literal[0] = 0
    execution_authorized: Literal[False] = False


def _provider(stream: str, sender: str) -> str:
    return json.dumps([stream, sender], separators=(",", ":"))


def _identity(record: CapRecord) -> SourceIdentity:
    if record.sent.utc is None:
        raise ValueError("CAP sent time is unavailable")
    return SourceIdentity(
        family=record.context.family,
        provider_id=_provider(record.context.stream_id, record.sender),
        message_id=record.identifier,
        version_id=record.sent.utc.isoformat(),
        raw_sha256=record.context.raw_sha256,
    )


def inspect_authored_cap(sources: Sequence[CapSource]) -> AuthoredCapChain:
    """Read supplied authored bytes only; no capture/admission/reference quota authority."""
    if len(sources) > 500 or sum(len(s.data) for s in sources) > 50_000_000:
        raise ValueError("Authored CAP input bound exceeded")
    checked = [CapSource.model_validate(s.model_dump()) for s in sources]
    if any(not s.context.stream_id.startswith("AUTHORED-") for s in checked):
        raise ValueError("This adapter requires explicit AUTHORED- source streams")
    policy = inspect_cap(checked)
    records = {d.record.version_key: d.record for d in policy.decoded if d.record is not None}
    contexts = []
    unadapted: dict[str, list[str]] = {}
    for key, record in records.items():
        candidates = [c for c in policy.candidates if c.child_version == key]
        reasons: list[str] = [
            c.disposition
            for c in candidates
            if c.disposition
            not in {
                "RESOLVED_CANDIDATE",
                "MISSING_PARENT",
            }
        ]
        if record.message_type not in {"Alert", "Update", "Cancel"}:
            reasons.append("UNSUPPORTED_MESSAGE_TYPE")
        if record.message_type in {"Update", "Cancel"} and not candidates:
            reasons.append("UPDATE_OR_CANCEL_WITHOUT_REFERENCES")
        if record.message_type == "Alert" and candidates:
            reasons.append("ALERT_WITH_REFERENCES")
        reasons.extend(
            issue
            for issue in record.diagnostics
            if issue
            in {
                "SENT_NONCONFORMANT",
                "NONCONFORMANT_IDENTIFIER",
                "NONCONFORMANT_SENDER",
                "BODY_ABSENT_NON_CANCEL",
                "ORDINARY_PUBLIC_CLAIM_CONTEXT_UNSUPPORTED",
            }
        )
        if reasons:
            unadapted[key] = sorted(set(reasons))
            continue
        declared: list[SourceReference] = []
        available: list[SourceIdentity] = []
        missing: list[SourceReference] = []
        for candidate in candidates:
            if candidate.disposition == "RESOLVED_CANDIDATE":
                if candidate.parent_version is None:
                    raise ValueError("Resolved policy candidate has no parent version")
                parent = _identity(records[candidate.parent_version])
                reference = SourceReference(**parent.model_dump(), identity_reason=None)
                if reference not in declared:
                    declared.append(reference)
                    available.append(parent)
            else:
                # Policy classified MISSING_PARENT only after strict token/time parsing.
                sender, identifier, sent = candidate.reference.split(",")
                reference = SourceReference(
                    family=record.context.family,
                    provider_id=_provider(record.context.stream_id, sender),
                    message_id=identifier,
                    version_id=datetime.fromisoformat(sent).astimezone(UTC).isoformat(),
                    raw_sha256=None,
                    identity_reason="Declared CAP parent bytes absent from authored inputs",
                )
                if reference not in declared:
                    declared.append(reference)
                    missing.append(reference)
        relation: Literal["NEW_ALERT", "UPDATE", "CANCEL"]
        if record.message_type == "Alert":
            relation = "NEW_ALERT"
        elif record.message_type == "Update":
            relation = "UPDATE"
        else:
            relation = "CANCEL"
        contexts.append(
            SourceContext(
                relation=relation,
                current_source=_identity(record),
                header_only=record.message_type == "Cancel" and not record.infos,
                declared_predecessors=declared,
                available_direct_predecessors=available,
                missing_direct_predecessors=missing,
                missing_older_predecessors=[],
                older_context_status="UNKNOWN",
                context_reason="Policy candidates do not establish complete older context; "
                "inspect retained CAP ancestry diagnostics",
            )
        )
    chain = inspect_chain(ChainInput(contexts=contexts)) if contexts else None
    return AuthoredCapChain(policy=policy, chain=chain, unadapted_versions=unadapted)
