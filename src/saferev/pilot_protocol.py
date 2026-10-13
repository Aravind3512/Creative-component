"""Preflight frozen pilot inputs and render a source-only task; never run a model."""

import argparse
import hashlib
import json
import sys
from pathlib import Path

import httpx
import pydantic
import pydantic_core

from saferev.development_packet import build_saved_packet
from saferev.proposal_dry_run import ProposalBatch, packet_digest

PILOT_DIR = Path("outputs/proposal_pilot_v1")
PACKET = Path("outputs/development_packet.json")
PROTOCOL = PILOT_DIR / "protocol.json"
PROMPT = PILOT_DIR / "proposer_prompt.txt"
SCHEMA = PILOT_DIR / "proposal_schema.json"
TARGETS = [1, 5, 9, 10, 14]

# Version-one byte identities are deliberate: editing instructions requires a new protocol.
FROZEN_FILES = {
    str(PACKET): "f965ef655089c8571ff135b15512b76668ae3fa8355def9ee9d8efda75f73252",
    str(PROMPT): "4cf2afdce2abdaaff8b789896fcc79f205872c787f90e1e1a1d08a628465d013",
    str(SCHEMA): "bb9319ab613127815f3ba7bd52e327971f8f2ac3bfe83e9d6250ab6c839f6764",
}
CODE_FILES = (
    "__init__.py",
    "agent_annotation_audit.py",
    "agent_annotation_v2.py",
    "agent_annotation_v2_audit.py",
    "agent_annotation_v2_update_audit.py",
    "cap.py",
    "chains.py",
    "corpus_audit.py",
    "development_packet.py",
    "eval_split.py",
    "http.py",
    "pilot_protocol.py",
    "proposal_dry_run.py",
    "schemas.py",
    "source_manifest.py",
    "storage.py",
)


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _read(path: Path) -> bytes:
    if not path.resolve().is_relative_to(Path.cwd().resolve()):
        raise ValueError("pilot input must remain inside the project")
    return path.read_bytes()


def _unique_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def _object(data: bytes) -> dict[str, object]:
    value = json.loads(data, object_pairs_hook=_unique_object)
    if not isinstance(value, dict):
        raise ValueError("pilot artifact must be a JSON object")
    return value


def prepare_protocol() -> tuple[dict[str, object], str]:
    """Rebuild source inputs and the exact procedure; return data without writing it."""
    contents = {name: _read(Path(name)) for name in FROZEN_FILES}
    for name, expected in FROZEN_FILES.items():
        if _sha(contents[name]) != expected:
            raise ValueError(f"frozen input changed: {name}")
    packet = _object(contents[str(PACKET)])
    if packet_digest(packet) != packet_digest(build_saved_packet()):
        raise ValueError("saved packet differs from rebuilt source inputs")
    schema = _object(contents[str(SCHEMA)])
    if packet_digest(schema) != packet_digest(ProposalBatch.model_json_schema()):
        raise ValueError("saved proposal schema differs from current contract")
    targets = packet.get("targets")
    if not isinstance(targets, list) or not all(isinstance(t, dict) for t in targets):
        raise ValueError("packet lacks target records")
    if [target.get("candidate_index") for target in targets] != TARGETS:
        raise ValueError("pilot target identity or order changed")
    if packet.get("execution_enabled") is not False:
        raise ValueError("pilot execution must remain disabled")

    # Full packet context is retained. Provenance paths and CAP instructions are inert data.
    payload = {
        "packet_sha256": packet_digest(packet),
        "source_packet": packet,
        "proposal_schema": schema,
    }
    task = contents[str(PROMPT)].decode("utf-8") + "\n" + json.dumps(
        payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False
    ) + "\n"
    protocol: dict[str, object] = {
        "protocol_id": "headline-source-only-pilot-v1",
        "frozen_local_date": "2026-10-09",
        "timezone": "America/Chicago",
        "step": "1.2",
        "execution_enabled": False,
        "allowed_proposer_files": [],
        "allowed_proposer_tools": [],
        "input_delivery": "exact rendered task inline, with no inherited conversation",
        "input_file_sha256": dict(FROZEN_FILES),
        "packet_canonical_sha256": packet_digest(packet),
        "schema_canonical_sha256": packet_digest(schema),
        "task_utf8_sha256": _sha(task.encode("utf-8")),
        "task_utf8_bytes": len(task.encode("utf-8")),
        "target_indices": list(TARGETS),
        "validation_runtime": {
            "python": sys.version.split()[0],
            "pydantic": pydantic.__version__,
            "pydantic_core": pydantic_core.__version__,
            "httpx": httpx.__version__,
        },
        "model_request": {
            "interface": "collaboration.spawn_agent",
            "model": "gpt-6-astra",
            "reasoning_effort": "medium",
            "fork_turns": "none",
            "uncontrolled": ["temperature", "top_p", "seed", "model_snapshot",
                             "output_token_limit", "inherited_system_tool_context"],
            "provider_substitution_allowed": False,
        },
        "retry_policy": {
            "maximum_attempts": 2,
            "maximum_transient_retries": 1,
            "retry_only": "transport failure or transient service error before usable output",
            "identical_task_and_settings": True,
            "new_context_each_attempt": True,
            "preserve_partial_output_and_errors": True,
            "never_retry": ["invalid JSON", "structural rejection", "missing targets",
                            "semantic disagreement", "undesired decisions"],
            "quota_or_persistent_unavailability": "blocked; checkpoint without substitution",
        },
        "output_policy": {
            "attempt_directory_pattern": "outputs/proposal_pilot_v1/attempt_01 or attempt_02",
            "raw_first": "Save exact returned text as raw_response.txt before any parsing.",
            "no_overwrite": True,
            "parse": (
                "json.loads on raw text with duplicate-key rejection, then ProposalBatch "
                "validation; no repairs"
            ),
            "structural_check": "saferev.proposal_dry_run.check_saved_proposals",
            "record": ["invocation.json", "raw_response.txt", "parse_report.json",
                       "structural_report.json", "outcomes.json"],
            "invocation_fields": ["protocol_file_sha256", "task_utf8_sha256", "attempt_number",
                                  "requested_model_settings", "reported_model_metadata",
                                  "agent_id", "start_utc", "end_utc", "visible_tool_activity",
                                  "isolation_observability", "errors", "retry_reason"],
            "no_response": "Record invocation error and absent response; do not fabricate text.",
            "failed_validation": "Record failure with no result; account for every target.",
            "raw_preservation_failure": "Stop before parsing or retrying; report blocker.",
            "tool_use_or_input_contamination": (
                "Preserve attempt, flag protocol deviation; no retry."
            ),
            "unknown_tool_observability": "Record unverified isolation, never claim enforcement.",
            "semantic_review": "Separate silver review in Step 1.4, never auto-execution.",
        },
        "source_code_sha256": {
            str(Path("src/saferev") / name): _sha(_read(Path("src/saferev") / name))
            for name in CODE_FILES
        },
        "limits": [
            "Previously inspected five-target, single-review-group development pilot.",
            "Curated scope questions and missing older ancestry remain explicit.",
            "Coordinator reconstruction reads source manifests and curated targets, not answers.",
            "Proposer receives only the frozen prompt, source packet and proposal schema.",
            "No-tool isolation is an instruction, not a filesystem/tool sandbox guarantee.",
            "Same-family proposer and annotation models may share correlated errors.",
            "Schema omits some Pydantic validators; prompt and pinned checker specify them.",
            "Hashes detect drift against this freeze; they do not authenticate the source.",
            "Model output is not guaranteed deterministic; deterministic inputs are reproducible.",
            "This agent configuration does not select the final application runtime.",
        ],
    }
    return protocol, task


def check_protocol() -> tuple[dict[str, object], str]:
    """Reject any frozen-manifest drift, including extra keys and code/config changes."""
    expected, task = prepare_protocol()
    raw = _read(PROTOCOL)
    if packet_digest(_object(raw)) != packet_digest(expected):
        raise ValueError("frozen pilot protocol differs from current inputs, code or procedure")
    return {
        "status": "FROZEN_INPUTS_VALID",
        "protocol_id": expected["protocol_id"],
        "protocol_file_sha256": _sha(raw),
        "packet_canonical_sha256": expected["packet_canonical_sha256"],
        "schema_canonical_sha256": expected["schema_canonical_sha256"],
        "task_utf8_sha256": expected["task_utf8_sha256"],
        "task_utf8_bytes": expected["task_utf8_bytes"],
        "target_indices": list(TARGETS),
        "execution_enabled": False,
        "model_called": False,
        "meaning": "Preflight only: no proposal generated and no semantic review performed.",
    }, task


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--task", action="store_true", help="emit exact proposer message")
    args = parser.parse_args()
    report, task = check_protocol()
    if args.task:
        sys.stdout.write(task)
    else:
        print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
