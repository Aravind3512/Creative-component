"""Check targeted v2 Update labels against raw CAP records and fixed targets."""

import argparse
import hashlib
import json
from collections import Counter
from collections.abc import Sequence
from pathlib import Path
from typing import Literal

from pydantic import Field

from saferev.agent_annotation_audit import (
    CandidateLink,
    _declared_references,
    _field_values,
)
from saferev.agent_annotation_v2 import ClaimTarget
from saferev.agent_annotation_v2_audit import AgentV2Run, _inside_project
from saferev.schemas import StrictModel


class UpdateTarget(StrictModel):
    candidate_index: int = Field(ge=0)
    claim_target: ClaimTarget


class UpdateTargetManifest(StrictModel):
    protocol_version: Literal["agent-silver-v2-targets-1"]
    source_audit_sha256: str = Field(pattern=r"^[0-9a-f]{64}$")
    purpose: str
    targets: list[UpdateTarget]


def _source_field(field: str) -> bool:
    field = field.removeprefix("alert/")
    return field in {"info/headline", "info/description", "info/instruction"} or field.startswith(
        "info/parameter["
    )


def _missing_direct_references(
    link: CandidateLink, links: Sequence[CandidateLink], project_root: Path
) -> set[str]:
    child_path = _inside_project(project_root, link.child_file)
    resolved = {
        candidate.reference
        for candidate in links
        if candidate.source == link.source and candidate.child_message_id == link.child_message_id
    }
    return _declared_references(child_path) - resolved


def validate_update_run(
    run: AgentV2Run,
    links: Sequence[CandidateLink],
    manifest: UpdateTargetManifest,
    project_root: Path,
) -> None:
    """Reject mismatched identities, wrong fields, and unsupported complete-context labels."""
    expected = {i for i, link in enumerate(links) if link.child_message_type == "Update"}
    target_indices = [target.candidate_index for target in manifest.targets]
    run_indices = [item.candidate_index for item in run.items]
    if sorted(target_indices) != sorted(expected):
        raise ValueError("target manifest must cover every Update exactly once")
    if sorted(run_indices) != sorted(expected):
        raise ValueError("v2 Update run must cover every Update exactly once")
    targets = {target.candidate_index: target.claim_target for target in manifest.targets}
    for item in run.items:
        link = links[item.candidate_index]
        if (
            item.parent_message_id != link.parent_message_id
            or item.child_message_id != link.child_message_id
            or item.declared_reference != link.reference
            or item.source_relation != "UPDATE"
            or item.lifecycle_action != "SUPERSEDE_REFERENCED_ALERT"
        ):
            raise ValueError(f"candidate {item.candidate_index}: CAP relationship mismatch")
        if item.claim_target != targets[item.candidate_index]:
            raise ValueError(f"candidate {item.candidate_index}: fixed claim target mismatch")
        if item.claim_decision == "NOT_ASSESSED":
            raise ValueError(f"candidate {item.candidate_index}: target must be assessed")
        parent_path = _inside_project(project_root, link.parent_file)
        child_path = _inside_project(project_root, link.child_file)
        if link.parent_message_id not in _field_values(parent_path, "identifier"):
            raise ValueError(f"candidate {item.candidate_index}: parent identity mismatch")
        if link.child_message_id not in _field_values(child_path, "identifier"):
            raise ValueError(f"candidate {item.candidate_index}: child identity mismatch")
        if "Update" not in _field_values(child_path, "msgType"):
            raise ValueError(f"candidate {item.candidate_index}: child is not an Update")
        if link.reference not in _declared_references(child_path):
            raise ValueError(f"candidate {item.candidate_index}: child lacks declared reference")
        sender = _field_values(parent_path, "sender")
        sent = _field_values(parent_path, "sent")
        if len(sender) != 1 or len(sent) != 1:
            raise ValueError(f"candidate {item.candidate_index}: parent CAP tuple incomplete")
        if ",".join((sender[0], link.parent_message_id, sent[0])) != link.reference:
            raise ValueError(f"candidate {item.candidate_index}: CAP tuple mismatch")

        missing = _missing_direct_references(link, links, project_root)
        if missing and item.claim_decision != "DEFER":
            raise ValueError(f"candidate {item.candidate_index}: missing direct predecessor")
        allowed_files = {link.parent_file, link.child_file}
        evidenced_files: set[str] = set()
        for evidence in item.semantic_evidence:
            if evidence.file not in allowed_files:
                raise ValueError(
                    f"candidate {item.candidate_index}: semantic evidence scope invalid"
                )
            if item.claim_decision in {"APPLY", "PRESERVE"} and not _source_field(
                evidence.field
            ):
                raise ValueError(f"candidate {item.candidate_index}: change lacks body evidence")
            path = _inside_project(project_root, evidence.file)
            if not any(evidence.quote in value for value in _field_values(path, evidence.field)):
                raise ValueError(f"candidate {item.candidate_index}: quote absent from CAP field")
            evidenced_files.add(evidence.file)
        if item.claim_decision in {"APPLY", "PRESERVE"} and evidenced_files != allowed_files:
            raise ValueError(f"candidate {item.candidate_index}: comparison needs both records")


def audit_update_runs(
    runs: Sequence[AgentV2Run],
    links: Sequence[CandidateLink],
    manifest: UpdateTargetManifest,
    project_root: Path,
) -> dict[str, object]:
    if not runs:
        raise ValueError("at least one v2 Update run is required")
    for run in runs:
        validate_update_run(run, links, manifest, project_root)
    expected = sorted(i for i, link in enumerate(links) if link.child_message_type == "Update")
    incomplete = [i for i in expected if _missing_direct_references(links[i], links, project_root)]
    report: dict[str, object] = {
        "label_status": "agent-silver-v2 targeted pilot; not semantic gold or measured accuracy",
        "candidate_indices": expected,
        "missing_direct_predecessor_indices": incomplete,
        "runs": [
            {
                "annotator": run.annotator,
                "decision_counts": dict(Counter(item.claim_decision for item in run.items)),
            }
            for run in runs
        ],
    }
    if len(runs) == 2:
        first = {item.candidate_index: item.claim_decision for item in runs[0].items}
        second = {item.candidate_index: item.claim_decision for item in runs[1].items}
        report["decision_comparison"] = {
            "same": sum(first[index] == second[index] for index in expected),
            "total": len(expected),
            "disagreements": [
                {"candidate_index": index, "first": first[index], "second": second[index]}
                for index in expected
                if first[index] != second[index]
            ],
        }
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audit", type=Path, required=True)
    parser.add_argument("--targets", type=Path, required=True)
    parser.add_argument("--run", type=Path, action="append", required=True)
    parser.add_argument("--rubric", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    audit_bytes = args.audit.read_bytes()
    audit_data = json.loads(audit_bytes)
    raw_links = audit_data.get("candidate_reference_links")
    if not isinstance(raw_links, list):
        raise ValueError("CAP audit has no candidate reference links")
    links = [CandidateLink.model_validate(link) for link in raw_links]
    manifest = UpdateTargetManifest.model_validate_json(args.targets.read_text(encoding="utf-8"))
    if hashlib.sha256(audit_bytes).hexdigest() != manifest.source_audit_sha256:
        raise ValueError("target manifest does not match the CAP audit")
    runs = [AgentV2Run.model_validate_json(path.read_text(encoding="utf-8")) for path in args.run]
    report = audit_update_runs(runs, links, manifest, Path.cwd())
    input_paths = [args.audit, args.targets, args.rubric, *args.run]
    report["input_sha256"] = {
        str(path): hashlib.sha256(path.read_bytes()).hexdigest() for path in input_paths
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
