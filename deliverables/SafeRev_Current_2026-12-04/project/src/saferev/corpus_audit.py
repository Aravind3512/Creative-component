"""Read-only audit of saved CAP XML and candidate reference links.

The local corpus names IPAWS archive files ``ipaws-*.xml``; other saved XML
is treated as NWS. This naming convention is not source authentication.
"""

import argparse
import json
from collections import Counter
from pathlib import Path

from saferev.cap import CapIngestError, parse_cap_xml
from saferev.chains import inspect_references, message_fingerprint
from saferev.schemas import NormalizedMessage


def audit_saved_cap(raw_dir: Path) -> tuple[dict[str, object], list[NormalizedMessage]]:
    """Return a bounded candidate audit and parsed snapshots without changing raw files."""
    files = sorted(raw_dir.glob("*.xml"))
    messages: list[NormalizedMessage] = []
    failed: list[dict[str, str]] = []
    for path in files:
        source = "IPAWS" if path.name.startswith("ipaws-") else "NWS"
        try:
            message = parse_cap_xml(path.read_bytes(), path, source=source)
            if source == "IPAWS":
                message = message.model_copy(update={"archived": True})
            messages.append(message)
        except (CapIngestError, OSError) as error:
            failed.append({"file": str(path), "reason": str(error)})

    inspection = inspect_references(messages)
    by_fingerprint = {
        message_fingerprint(message): message for message in inspection.messages
    }
    link_rows = []
    resolved_by_child: Counter[str] = Counter()
    for link in inspection.links:
        parent = by_fingerprint[link.parent_fingerprint]
        child = by_fingerprint[link.child_fingerprint]
        resolved_by_child[link.child_fingerprint] += 1
        link_rows.append(
            {
                "source": child.source,
                "parent_message_id": parent.message_id,
                "child_message_id": child.message_id,
                "child_message_type": child.message_type,
                "parent_file": str(parent.raw_path),
                "child_file": str(child.raw_path),
                "reference": link.reference,
            }
        )

    cancellations = [
        {
            "source": message.source,
            "message_id": message.message_id,
            "file": str(message.raw_path),
            "references": message.references,
            "resolved_reference_count": resolved_by_child[message_fingerprint(message)],
            "has_info_block": False,
        }
        for message in inspection.messages
        if message.message_type == "Cancel"
        and message.structured_fields.get("info_present") is False
    ]
    audit: dict[str, object] = {
        "method": (
            "Read saved CAP XML only. IPAWS source follows the local ipaws- filename convention; "
            "links are candidates, not authenticated or semantically verified chains."
        ),
        "xml_files": len(files),
        "parsed": len(messages),
        "unique_snapshots": len(inspection.messages),
        "source_counts": dict(sorted(Counter(message.source for message in messages).items())),
        "header_only_cancellation_count": len(cancellations),
        "header_only_cancellations": cancellations,
        "candidate_reference_link_count": len(link_rows),
        "candidate_reference_links": link_rows,
        "reference_issues": inspection.issues,
        "failed_records": failed,
    }
    return audit, inspection.messages


def main() -> None:
    parser = argparse.ArgumentParser(description="Audit saved CAP reference candidates")
    parser.add_argument("--raw-dir", type=Path, default=Path("data/raw"))
    parser.add_argument(
        "--audit-output", type=Path, default=Path("outputs/CAP_cancellation_audit.json")
    )
    parser.add_argument(
        "--snapshots-output",
        type=Path,
        default=Path("outputs/CAP_snapshots_with_cancellations.json"),
    )
    args = parser.parse_args()
    audit, messages = audit_saved_cap(args.raw_dir)
    args.audit_output.parent.mkdir(parents=True, exist_ok=True)
    args.snapshots_output.parent.mkdir(parents=True, exist_ok=True)
    args.audit_output.write_text(json.dumps(audit, indent=2) + "\n", encoding="utf-8")
    args.snapshots_output.write_text(
        json.dumps([message.model_dump(mode="json") for message in messages], indent=2) + "\n",
        encoding="utf-8",
    )
    print(
        f"Parsed {audit['parsed']}/{audit['xml_files']} XML files; "
        f"{audit['header_only_cancellation_count']} header-only cancellations; "
        f"{audit['candidate_reference_link_count']} candidate links."
    )


if __name__ == "__main__":
    main()
