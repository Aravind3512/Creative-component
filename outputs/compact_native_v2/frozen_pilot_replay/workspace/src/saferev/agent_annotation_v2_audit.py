"""Check v2 lifecycle-only Cancel labels against saved CAP source records."""

import argparse
import hashlib
import json
import xml.etree.ElementTree as ET
from collections.abc import Sequence
from pathlib import Path

from saferev.agent_annotation_audit import CandidateLink
from saferev.agent_annotation_v2 import AgentAnnotationV2
from saferev.schemas import StrictModel


class AgentV2Run(StrictModel):
    annotator: str
    items: list[AgentAnnotationV2]


def _inside_project(project_root: Path, relative_path: str) -> Path:
    path = (project_root / relative_path).resolve()
    if not path.is_relative_to(project_root.resolve()):
        raise ValueError(f"CAP path escapes the project: {relative_path}")
    return path


def _required_text(root: ET.Element, name: str) -> str:
    value = root.findtext(f"./{{*}}{name}")
    if not value:
        raise ValueError(f"CAP record lacks {name}")
    return value


def validate_cancel_run(
    run: AgentV2Run, links: Sequence[CandidateLink], project_root: Path
) -> None:
    """Validate a complete lifecycle-only pass over resolved Cancel candidates."""
    expected = {i for i, link in enumerate(links) if link.child_message_type == "Cancel"}
    indices = [item.candidate_index for item in run.items]
    if len(indices) != len(expected) or set(indices) != expected:
        raise ValueError("v2 Cancel run must cover each Cancel candidate exactly once")
    for item in run.items:
        link = links[item.candidate_index]
        if (
            item.parent_message_id != link.parent_message_id
            or item.child_message_id != link.child_message_id
            or item.declared_reference != link.reference
            or item.source_relation != "CANCEL"
            or item.lifecycle_action != "CANCEL_REFERENCED_ALERT"
        ):
            raise ValueError(f"candidate {item.candidate_index}: CAP relationship mismatch")
        if item.claim_target is not None or item.claim_decision != "NOT_ASSESSED":
            raise ValueError(f"candidate {item.candidate_index}: pass must be lifecycle-only")
        parent = ET.parse(_inside_project(project_root, link.parent_file)).getroot()
        child = ET.parse(_inside_project(project_root, link.child_file)).getroot()
        if _required_text(parent, "identifier") != link.parent_message_id:
            raise ValueError(f"candidate {item.candidate_index}: parent identity mismatch")
        if _required_text(child, "identifier") != link.child_message_id:
            raise ValueError(f"candidate {item.candidate_index}: child identity mismatch")
        if _required_text(child, "msgType") != "Cancel":
            raise ValueError(f"candidate {item.candidate_index}: child is not a Cancel")
        parent_tuple = ",".join(
            _required_text(parent, field) for field in ("sender", "identifier", "sent")
        )
        if parent_tuple != link.reference:
            raise ValueError(f"candidate {item.candidate_index}: CAP tuple mismatch")
        references = set(_required_text(child, "references").split())
        if link.reference not in references:
            raise ValueError(f"candidate {item.candidate_index}: child lacks declared reference")
        if child.findall("./{*}info"):
            raise ValueError(f"candidate {item.candidate_index}: child has an info block")


def audit_cancel_runs(
    runs: Sequence[AgentV2Run], links: Sequence[CandidateLink], project_root: Path
) -> dict[str, object]:
    if not runs:
        raise ValueError("at least one v2 Cancel run is required")
    for run in runs:
        validate_cancel_run(run, links, project_root)
    indices = sorted(i for i, link in enumerate(links) if link.child_message_type == "Cancel")
    return {
        "label_status": "agent-silver-v2 lifecycle-only; no current claim assessed",
        "candidate_indices": indices,
        "run_count": len(runs),
        "runs": [
            {"annotator": run.annotator, "validated_items": len(run.items)} for run in runs
        ],
        "limits": [
            "The source-declared cancellation is not source authentication.",
            "NOT_ASSESSED does not mean physical conditions resolved or stayed unchanged.",
            "The v1 seven-way semantic disagreement remains unresolved.",
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audit", required=True, type=Path)
    parser.add_argument("--run", required=True, action="append", type=Path)
    parser.add_argument("--rubric", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    raw_audit = json.loads(args.audit.read_text(encoding="utf-8"))
    raw_links = raw_audit.get("candidate_reference_links")
    if not isinstance(raw_links, list):
        raise ValueError("CAP audit has no candidate reference links")
    links = [CandidateLink.model_validate(link) for link in raw_links]
    runs = [AgentV2Run.model_validate_json(path.read_text(encoding="utf-8")) for path in args.run]
    result = audit_cancel_runs(runs, links, Path.cwd())
    input_paths = [args.audit, args.rubric, *args.run]
    result["input_sha256"] = {
        str(path): hashlib.sha256(path.read_bytes()).hexdigest() for path in input_paths
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
