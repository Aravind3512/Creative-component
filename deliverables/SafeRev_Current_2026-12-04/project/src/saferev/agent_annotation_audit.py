"""Validate model-produced CAP annotations without treating them as gold labels."""

import argparse
import json
import re
import xml.etree.ElementTree as ET
from collections import Counter
from collections.abc import Sequence
from pathlib import Path

from pydantic import Field, field_validator

from saferev.schemas import StrictModel


class CandidateLink(StrictModel):
    source: str
    parent_message_id: str
    child_message_id: str
    child_message_type: str
    parent_file: str
    child_file: str
    reference: str


class AgentEvidence(StrictModel):
    file: str
    field: str
    quote: str = Field(min_length=1)

    @field_validator("quote")
    @classmethod
    def quote_has_content(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("evidence quote must contain non-whitespace text")
        return value


class AgentAnnotation(StrictModel):
    candidate_index: int = Field(ge=0)
    parent_message_id: str
    child_message_id: str
    link_verdict: str
    lifecycle_relation: str
    semantic_decision: str
    semantic_change: str | None
    affected_scope: str | None
    evidence: list[AgentEvidence] = Field(min_length=1)
    missing_context: list[str]
    confidence: str
    rationale: str


class AgentRun(StrictModel):
    annotator: str
    protocol_version: str
    items: list[AgentAnnotation]


def _safe_file(root: Path, relative_path: str) -> Path:
    path = (root / relative_path).resolve()
    if not path.is_relative_to(root.resolve()):
        raise ValueError(f"source path escapes the project: {relative_path}")
    return path


def _field_values(path: Path, selector: str) -> list[str]:
    selector = selector.removeprefix("alert/")
    document = ET.parse(path)
    root = document.getroot()
    if selector in {"identifier", "sender", "sent", "msgType", "references"}:
        return [node.text or "" for node in root.findall(f"./{{*}}{selector}")]
    if selector in {"info/headline", "info/description", "info/instruction"}:
        name = selector.partition("/")[2]
        return [node.text or "" for node in root.findall(f"./{{*}}info/{{*}}{name}")]
    match = re.fullmatch(r"info/parameter\[([^]]+)\]/value", selector)
    if match is None:
        raise ValueError(f"unsupported CAP evidence field: {selector}")
    values: list[str] = []
    for parameter in root.findall("./{*}info/{*}parameter"):
        parameter_name = parameter.findtext("./{*}valueName")
        if parameter_name == match.group(1):
            values.append(parameter.findtext("./{*}value") or "")
    return values


def _declared_references(path: Path) -> set[str]:
    root = ET.parse(path).getroot()
    text = root.findtext("./{*}references") or ""
    return set(text.split())


def validate_run(
    run: AgentRun, links: Sequence[CandidateLink], project_root: Path
) -> None:
    """Check identity and exact field evidence for every candidate, once."""
    indices = [item.candidate_index for item in run.items]
    if sorted(indices) != list(range(len(links))):
        raise ValueError("annotation indices must cover each candidate exactly once")
    if run.protocol_version != "agent-silver-v1":
        raise ValueError("unsupported agent annotation protocol")
    for item in run.items:
        link = links[item.candidate_index]
        parent_path = _safe_file(project_root, link.parent_file)
        child_path = _safe_file(project_root, link.child_file)
        if link.parent_message_id not in _field_values(parent_path, "identifier"):
            raise ValueError(f"candidate {item.candidate_index}: parent XML identity mismatch")
        if link.child_message_id not in _field_values(child_path, "identifier"):
            raise ValueError(f"candidate {item.candidate_index}: child XML identity mismatch")
        if link.reference not in _declared_references(child_path):
            raise ValueError(f"candidate {item.candidate_index}: reference absent from child XML")
        if (item.parent_message_id, item.child_message_id) != (
            link.parent_message_id,
            link.child_message_id,
        ):
            raise ValueError(f"candidate {item.candidate_index}: message identity mismatch")
        if item.lifecycle_relation != link.child_message_type.upper():
            raise ValueError(f"candidate {item.candidate_index}: lifecycle relation mismatch")
        if item.link_verdict not in {"RESOLVED_REFERENCE", "UNCERTAIN"}:
            raise ValueError(f"candidate {item.candidate_index}: invalid link verdict")
        if item.semantic_decision not in {"APPLY", "PRESERVE", "DEFER"}:
            raise ValueError(f"candidate {item.candidate_index}: invalid semantic decision")
        if item.confidence not in {"HIGH", "MEDIUM", "LOW"}:
            raise ValueError(f"candidate {item.candidate_index}: invalid confidence")
        allowed_files = {link.parent_file, link.child_file}
        for evidence in item.evidence:
            if evidence.file not in allowed_files:
                raise ValueError(f"candidate {item.candidate_index}: evidence file is unrelated")
            source = _safe_file(project_root, evidence.file)
            if not any(evidence.quote in value for value in _field_values(source, evidence.field)):
                raise ValueError(
                    f"candidate {item.candidate_index}: quote absent from {evidence.field}"
                )


def audit_runs(
    runs: Sequence[AgentRun], links: Sequence[CandidateLink], project_root: Path
) -> dict[str, object]:
    """Report evidence validity, direct-reference gaps, and model agreement only."""
    if not runs:
        raise ValueError("at least one annotation run is required")
    for run in runs:
        validate_run(run, links, project_root)

    resolved_by_child: dict[tuple[str, str], set[str]] = {}
    for link in links:
        resolved_by_child.setdefault((link.source, link.child_message_id), set()).add(
            link.reference
        )
    completeness: list[dict[str, object]] = []
    for index, link in enumerate(links):
        declared = _declared_references(_safe_file(project_root, link.child_file))
        resolved = resolved_by_child[(link.source, link.child_message_id)]
        missing = sorted(declared - resolved)
        completeness.append(
            {
                "candidate_index": index,
                "direct_references_complete": not missing,
                "missing_direct_references": missing,
            }
        )

    report: dict[str, object] = {
        "label_status": "model-produced silver annotations; not human gold",
        "candidate_count": len(links),
        "runs": [
            {
                "annotator": run.annotator,
                "semantic_decision_counts": dict(
                    Counter(item.semantic_decision for item in run.items)
                ),
            }
            for run in runs
        ],
        "source_completeness": completeness,
    }
    if len(runs) == 2:
        first = {item.candidate_index: item for item in runs[0].items}
        second = {item.candidate_index: item for item in runs[1].items}
        disagreements = [
            {
                "candidate_index": index,
                "first": first[index].semantic_decision,
                "second": second[index].semantic_decision,
            }
            for index in range(len(links))
            if first[index].semantic_decision != second[index].semantic_decision
        ]
        report["decision_agreement"] = {
            "same": len(links) - len(disagreements),
            "total": len(links),
            "disagreements": disagreements,
        }
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audit", type=Path, required=True)
    parser.add_argument("--run", action="append", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    audit_data = json.loads(args.audit.read_text(encoding="utf-8"))
    raw_links = audit_data.get("candidate_reference_links")
    if not isinstance(raw_links, list):
        raise ValueError("CAP audit has no candidate reference link list")
    links = [CandidateLink.model_validate(link) for link in raw_links]
    runs = [
        AgentRun.model_validate_json(path.read_text(encoding="utf-8"))
        for path in args.run
    ]
    report = audit_runs(runs, links, Path.cwd())
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
