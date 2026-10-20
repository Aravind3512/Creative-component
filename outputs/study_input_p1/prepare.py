"""Approved offline P1 preparation; refuses to replace saved measurements."""

import hashlib
import importlib.util
import json
import time
from datetime import UTC, datetime
from pathlib import Path

import httpx

from saferev.group_registry import GroupRegistry
from saferev.model_runtime.operational_probe import candidate_payload
from saferev.model_runtime.study_input import (
    INSTRUCTIONS,
    decode_study_input,
    encode_study_input,
    preparation_configuration,
)
from saferev.research_contract import ResearchPacket, canonical, digest
from saferev.research_model import LocalOllama
from saferev.research_native import NativeAssessment, compact_sources, declared_extraction
from saferev.source_views.packet import PreparedDomainPacket, annotation_payload

OUT = Path(__file__).resolve().parent / "revision_2"


def forbidden(*args, **kwargs):
    raise AssertionError("P1 forbids HTTP, inference and registry writes")


def real_payloads():
    prepared = PreparedDomainPacket.model_validate_json(
        Path("outputs/wzdx_domain_packet_v1/prepared_real.json").read_bytes()
    )
    annotation = annotation_payload(prepared.draft)
    current = {c.predicate: c for c in prepared.draft.current_extraction.claims}
    operations = []
    for old in prepared.draft.packet.prior_claims:
        new = current[old.predicate]
        confirm = old.predicate == "vehicle_impact"
        operations.append({
            "operation": "CONFIRM" if confirm else "REPLACE",
            "target_id": old.claim_id,
            "candidate_id": None if confirm else new.claim_id,
            "expected_claim": old.model_dump(mode="json"),
            "proposed_claim": None if confirm else new.model_dump(mode="json"),
        })
    verification = {
        **annotation,
        "candidate_contract": "UNTRUSTED_NATIVE_CANDIDATE_NOT_EXECUTABLE",
        "assessment": {
            "decision": "APPLY", "operations": operations, "preserve_ids": [],
            "lifecycle": "NONE", "reference_indices": [], "preserved_claims": [],
        },
    }
    return annotation, verification


def main():
    OUT.mkdir(exist_ok=True)
    if (OUT / "summary.json").exists() or (OUT / "configuration.json").exists():
        raise RuntimeError("P1 evidence exists; no silent replacement")
    httpx.Client = forbidden
    LocalOllama.generate = forbidden
    GroupRegistry._append = forbidden
    original_open = Path.open

    def guarded_open(path, *args, **kwargs):
        if path.parent.name == "raw":
            raise AssertionError("P1 cannot reopen original parents")
        return original_open(path, *args, **kwargs)

    Path.open = guarded_open
    started = datetime.now(UTC).isoformat()
    mono = time.monotonic()
    configuration = preparation_configuration()
    (OUT / "configuration.json").write_bytes(canonical(configuration) + b"\n")
    (OUT / "DECODING_INSTRUCTIONS.txt").write_text(INSTRUCTIONS + "\n")
    old_manifest = Path("outputs/week_one_operational_o1/manifest.json")
    manifest = json.loads(old_manifest.read_bytes())
    inputs = [old_manifest, Path("outputs/wzdx_domain_packet_v1/prepared_real.json")]
    payloads = {}
    for index, value in enumerate(manifest["plan"]["packets"], 1):
        packet = ResearchPacket.model_validate(value)
        result_path = old_manifest.parent / f"case_{index}_result.json"
        inputs.append(result_path)
        result = json.loads(result_path.read_bytes())
        native = NativeAssessment.model_validate(result["annotation"])
        payloads[f"o1_{index}_annotation"] = {
            "packet": packet.model_dump(mode="json"),
            "current_extraction": declared_extraction(packet).model_dump(mode="json"),
        }
        payloads[f"o1_{index}_verification"] = candidate_payload(packet, native)
    annotation, verification = real_payloads()
    payloads["real_annotation"] = annotation
    payloads["real_verification_authored_shape"] = verification
    measurements = {}
    for name, payload in payloads.items():
        original = canonical(payload)
        legacy = canonical(compact_sources(payload))
        encoded = encode_study_input(payload)
        compact = canonical(encoded)
        decoded = canonical(decode_study_input(json.loads(compact)))
        assert original == decoded
        assert compact == canonical(encode_study_input(json.loads(original)))
        assert len(compact) <= len(legacy)
        (OUT / f"{name}_original.json").write_bytes(original + b"\n")
        (OUT / f"{name}_compact.json").write_bytes(compact + b"\n")
        (OUT / f"{name}_decoded.json").write_bytes(decoded + b"\n")
        measurements[name] = {
            "original_sha256": digest(payload),
            "compact_sha256": digest(encoded),
            "decoded_sha256": hashlib.sha256(decoded).hexdigest(),
            "exact_canonical_roundtrip": True,
            "original_characters": len(original.decode()),
            "original_bytes": len(original),
            "legacy_source_table_characters": len(legacy.decode()),
            "compact_characters": len(compact.decode()),
            "compact_bytes": len(compact),
            "within_20000_character_bound": len(compact.decode()) <= 20000,
            "encoding": encoded["encoding"],
            "tables": {k: len(v) for k, v in encoded.get("tables", {}).items()},
            "token_context_fit_4096": "UNMEASURED",
        }
    inputs.append(Path("docs/project/WEEK_ONE_STUDY_INPUT_DECISION_2026-10-20.md"))
    summary = {
        "status": "OFFLINE_PREPARATION_COMPLETE_CONTEXT_FIT_UNMEASURED",
        "started_at": started, "ended_at": datetime.now(UTC).isoformat(),
        "elapsed_seconds": time.monotonic() - mono,
        "configuration_sha256": digest(configuration),
        "preparer_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "inputs": {str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs},
        "measurements": measurements,
        "instructions_characters": len(INSTRUCTIONS),
        "context_must_also_include": ["system instructions", "chat template", "schema", "output"],
        "tokenizer_packages_present": {
            p: importlib.util.find_spec(p) is not None
            for p in ("tokenizers", "transformers", "tiktoken", "llama_cpp", "sentencepiece")
        },
        "qualification_reservations_unchanged": 12, "study_reservations_unchanged": 0,
        "model_calls": 0, "registry_writes": 0, "original_parent_reopens": 0,
        "installations": 0, "allocation_changes": 0,
        "execution_authorized": False, "model_dispatch_authorized": False,
        "real_verification_candidate": "AUTHORED_FEASIBILITY_SHAPE_NOT_MODEL_OR_REFERENCE",
        "remaining_blocker": "Exact token/context fit and new-encoding operation not qualified",
    }
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary), flush=True)


if __name__ == "__main__":
    main()
