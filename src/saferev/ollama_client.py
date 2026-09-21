"""Minimal synchronous client for schema-constrained Ollama revisions."""

import json

import httpx
from pydantic import BaseModel, ConfigDict, ValidationError

from saferev.schemas import Claim, RevisionProposal

OLLAMA_CHAT_URL = "http://localhost:11434/api/chat"
DEFAULT_MODEL = "qwen3:4b"
MAX_CLAIMS = 1_000
MAX_MESSAGE_LENGTH = 100_000

SYSTEM_PROMPT = """You propose revisions to typed public-safety claims.
Return only a RevisionProposal matching the supplied JSON schema.
Return the minimum evidence-supported delta. Never change an unrelated claim.
Not mentioned does not mean cancelled. Use only supplied IDs for existing claims.
When an update gives a new value for an existing entity and predicate, use REPLACE
with that claim's target_claim_id. For example, an existing Zone X access_status
CLOSED plus "Zone X has reopened." means REPLACE that ID with new_value OPEN.
Do not use ADD in that case. Use ADD only for a genuinely new entity/predicate claim.
NOOP means the update is understood but
requires no mutation. DEFER means mutation may be needed but evidence is insufficient.
Every evidence_span must occur exactly, including case and punctuation, in source_message.
Never infer a change that is not explicitly supported by source_message.
If operations is non-empty, decision MUST be APPLY. If decision is NOOP or DEFER,
operations MUST be empty. An explicit reopening changes CLOSED to OPEN, so it is APPLY.
Example for an existing claim with ID zone-x-status and source "Zone X has reopened.":
{"decision":"APPLY","operations":[{"operation":"REPLACE",
"target_claim_id":"zone-x-status","new_value":"OPEN",
"evidence_span":"Zone X has reopened."}],"confidence":1.0,
"summary":"Zone X reopened."}"""


class OllamaClientError(RuntimeError):
    """A safe, user-displayable Ollama boundary failure."""


class _OllamaMessage(BaseModel):
    model_config = ConfigDict(extra="ignore")
    content: str


class _OllamaResponse(BaseModel):
    model_config = ConfigDict(extra="ignore")
    message: _OllamaMessage


def _user_prompt(
    prior_claims: list[Claim], source_message_id: str, source_message: str
) -> str:
    payload = {
        "prior_claims": [claim.model_dump(mode="json") for claim in prior_claims],
        "source_message_id": source_message_id,
        "source_message": source_message,
    }
    return json.dumps(payload, ensure_ascii=False, separators=(",", ":"))


def generate_revision(
    prior_claims: list[Claim],
    source_message_id: str,
    source_message: str,
    *,
    model: str = DEFAULT_MODEL,
    timeout_seconds: float = 180.0,
    client: httpx.Client | None = None,
) -> RevisionProposal:
    """Request and validate a structured revision proposal from Ollama."""
    if not prior_claims or len(prior_claims) > MAX_CLAIMS:
        raise OllamaClientError(f"prior_claims must contain 1 to {MAX_CLAIMS} claims")
    if not source_message_id or not source_message:
        raise OllamaClientError("source message ID and text must not be empty")
    if len(source_message) > MAX_MESSAGE_LENGTH:
        raise OllamaClientError("source message is too long")
    request_json = {
        "model": model,
        "stream": False,
        "think": False,
        "format": RevisionProposal.model_json_schema(),
        "options": {"temperature": 0, "num_predict": 256},
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": _user_prompt(prior_claims, source_message_id, source_message),
            },
        ],
    }
    owns_client = client is None
    active_client = client or httpx.Client(timeout=timeout_seconds)
    try:
        response = active_client.post(OLLAMA_CHAT_URL, json=request_json)
        response.raise_for_status()
        envelope = _OllamaResponse.model_validate(response.json())
        return RevisionProposal.model_validate_json(envelope.message.content)
    except (httpx.HTTPError, ValueError, ValidationError) as error:
        raise OllamaClientError(f"Ollama revision failed: {error}") from error
    finally:
        if owns_client:
            active_client.close()
