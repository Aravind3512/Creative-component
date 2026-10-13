"""Check saved NWS feed envelopes for exact missing CAP predecessors."""

import argparse
import hashlib
import json
import re
from collections import defaultdict
from collections.abc import Mapping, Sequence
from datetime import UTC, datetime
from pathlib import Path
from xml.etree import ElementTree

CAP_NS = "urn:oasis:names:tc:emergency:cap:1.2"
VTEC_PATTERN = re.compile(
    r"^/([OTEX])\.[A-Z]{3}\.([A-Z0-9]{4})\.([A-Z]{2})\.([A-Z])\.(\d{4})\."
)


def _cap_tuple(sender: object, identifier: object, sent: object) -> str | None:
    if not all(isinstance(value, str) and value for value in (sender, identifier, sent)):
        return None
    assert isinstance(sender, str) and isinstance(identifier, str) and isinstance(sent, str)
    try:
        timestamp = datetime.fromisoformat(sent)
    except ValueError:
        return None
    if timestamp.tzinfo is None or timestamp.utcoffset() is None:
        return None
    return f"{sender},{identifier},{timestamp.astimezone(UTC).isoformat()}"


def _vtec_event_keys(path: Path) -> list[str]:
    """Return issue-year plus the stable P-VTEC event fields, as review cues."""
    root = ElementTree.fromstring(path.read_bytes())
    sent = root.findtext(f"{{{CAP_NS}}}sent")
    if sent is None:
        return []
    year = datetime.fromisoformat(sent).year
    keys: set[str] = set()
    for parameter in root.findall(f".//{{{CAP_NS}}}parameter"):
        if parameter.findtext(f"{{{CAP_NS}}}valueName") != "VTEC":
            continue
        value = parameter.findtext(f"{{{CAP_NS}}}value") or ""
        match = VTEC_PATTERN.match(value)
        if match:
            product, office, phenomenon, significance, number = match.groups()
            keys.add(f"{year}:{product}:{office}:{phenomenon}:{significance}:{number}")
    return sorted(keys)


def build_recovery_audit(
    candidate_pairs: Sequence[Mapping[str, object]],
    envelope_paths: Sequence[Path],
) -> dict[str, object]:
    """Distinguish a feature's own tuple from a mere mention in its references."""
    affected: dict[str, set[int]] = defaultdict(set)
    declared_variants: dict[str, set[str]] = defaultdict(set)
    for pair in candidate_pairs:
        if pair.get("source") != "NWS":
            continue
        index = pair.get("candidate_index")
        if not isinstance(index, int):
            raise ValueError("candidate pair has no integer index")
        for field in ("parent_unresolved_references", "child_unresolved_references"):
            references = pair.get(field)
            if not isinstance(references, list) or not all(
                isinstance(reference, str) for reference in references
            ):
                raise ValueError(f"candidate pair has invalid {field}")
            for reference in references:
                parts = reference.split(",", maxsplit=2)
                canonical = _cap_tuple(*parts) if len(parts) == 3 else None
                if canonical is None:
                    raise ValueError(f"NWS missing predecessor is not a CAP tuple: {reference}")
                affected[canonical].add(index)
                declared_variants[canonical].add(reference)

    own_features: dict[str, set[str]] = defaultdict(set)
    reference_mentions: dict[str, set[str]] = defaultdict(set)
    for path in sorted(envelope_paths):
        envelope = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(envelope, dict) or not isinstance(envelope.get("features"), list):
            raise ValueError(f"NWS envelope has no features list: {path}")
        for feature in envelope["features"]:
            if not isinstance(feature, dict):
                continue
            properties = feature.get("properties")
            if not isinstance(properties, dict):
                continue
            own_tuple = _cap_tuple(
                properties.get("sender"), properties.get("id"), properties.get("sent")
            )
            if own_tuple in affected:
                own_features[own_tuple].add(str(path))
            references = properties.get("references")
            if not isinstance(references, list):
                continue
            for reference in references:
                if not isinstance(reference, dict):
                    continue
                mentioned = _cap_tuple(
                    reference.get("sender"),
                    reference.get("identifier"),
                    reference.get("sent"),
                )
                if mentioned in affected:
                    reference_mentions[mentioned].add(str(path))

    missing_rows = [
        {
            "canonical_reference": reference,
            "declared_reference_variants": sorted(declared_variants[reference]),
            "candidate_indices": sorted(indices),
            "primary_feature_envelopes": sorted(own_features[reference]),
            "reference_mention_envelopes": sorted(reference_mentions[reference]),
            "saved_envelope_recovery_status": (
                "primary feature available for separate validation"
                if own_features[reference]
                else "reference mention only; predecessor content unavailable"
                if reference_mentions[reference]
                else "not found in saved NWS envelopes"
            ),
        }
        for reference, indices in sorted(affected.items())
    ]
    pair_cues: list[dict[str, object]] = []
    for pair in candidate_pairs:
        if pair.get("source") != "NWS":
            continue
        parent_path = pair.get("parent_file")
        child_path = pair.get("child_file")
        if not isinstance(parent_path, str) or not isinstance(child_path, str):
            raise ValueError("NWS pair has no source file paths")
        pair_cues.append(
            {
                "candidate_index": pair["candidate_index"],
                "review_group_id": pair["review_group_id"],
                "parent_vtec_event_keys": _vtec_event_keys(Path(parent_path)),
                "child_vtec_event_keys": _vtec_event_keys(Path(child_path)),
            }
        )
    return {
        "method": (
            "Exact sender/identifier/sent tuple match against saved NWS JSON feature "
            "identities and reference mentions. VTEC event keys are review cues only; "
            "neither a reference mention nor a key proves a complete chain."
        ),
        "summary": {
            "saved_nws_envelopes_checked": len(envelope_paths),
            "distinct_missing_predecessor_tuples": len(missing_rows),
            "tuples_with_primary_feature": sum(bool(own_features[ref]) for ref in affected),
            "tuples_mentioned_as_reference": sum(
                bool(reference_mentions[ref]) for ref in affected
            ),
        },
        "missing_predecessors": missing_rows,
        "nws_pair_event_cues": pair_cues,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--manifest", type=Path, default=Path("outputs/CAP_source_completeness_groups.json")
    )
    parser.add_argument("--raw-dir", type=Path, default=Path("data/raw"))
    parser.add_argument(
        "--output", type=Path, default=Path("outputs/CAP_saved_envelope_recovery_audit.json")
    )
    args = parser.parse_args()
    manifest_bytes = args.manifest.read_bytes()
    manifest = json.loads(manifest_bytes)
    if not isinstance(manifest, dict) or not isinstance(manifest.get("candidate_pairs"), list):
        raise ValueError("source manifest has no candidate pair list")
    result = build_recovery_audit(
        manifest["candidate_pairs"], sorted(args.raw_dir.glob("nws-*.json"))
    )
    result["source_manifest_sha256"] = hashlib.sha256(manifest_bytes).hexdigest()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
