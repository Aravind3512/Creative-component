"""Four new authored scalar-domain runtime cases; no real-source or study credit."""

import json

from saferev.claim_contract import Family
from saferev.research_contract import ResearchPacket, canonical, digest
from saferev.research_demo import fixture_packet

CASES: tuple[tuple[Family, str, str, str], ...] = (
    ("NWS", "advisory_level", "MINOR", "MINOR"),
    ("IPAWS", "response_instruction", "SHELTER", "EVACUATE"),
    ("GTFS_RT", "service_status", "NORMAL", "REDUCED"),
    ("WZDX", "vehicle_impact", "ALL_LANES_CLOSED", "SOME_LANES_CLOSED"),
)


def qualification_packets() -> list[ResearchPacket]:
    """Generate new source bytes/identities; never modify or resample earlier fixtures."""
    packets = []
    for family, predicate, old_value, new_value in CASES:
        data = fixture_packet(family).model_dump(mode="json")
        for index, document in enumerate(data["documents"]):
            values = {f["field_path"]: f["text"] for f in document["fields"]}
            values.update(
                entity=f"WEEK-ONE-QUALIFICATION-{family}-ZONE-B",
                predicate=predicate,
                value=old_value if index == 0 else new_value,
                id=f"week-one-qualification-{family}",
                start_date="2026-10-18T00:00:00Z",
                end_date="2026-10-19T00:00:00Z",
            )
            geography = json.loads(values["geography"])
            geography["identifiers"][0]["identifier"] = "B"
            values["geography"] = canonical(geography).decode()
            document["fields"] = [
                {"field_path": key, "field_index": 0, "text": value}
                for key, value in values.items()
            ]
            document["source"].update(
                provider_id="AUTHORED-WEEK-ONE-QUALIFICATION",
                message_id=values["id"],
                raw_sha256=digest(values),
            )
        old, current = data["documents"]
        values = {f["field_path"]: f["text"] for f in old["fields"]}
        prior = data["prior_claims"][0]
        prior.update(
            claim_id=f"week-one-qualification-{family}-{predicate}",
            entity=values["entity"],
            predicate=predicate,
            value=old_value,
            source=old["source"],
            geography=json.loads(values["geography"]),
        )
        prior["validity_periods"][0]["start"]["instant"] = values["start_date"]
        prior["validity_periods"][0]["end"]["instant"] = values["end_date"]
        prior["citations"] = [
            {
                "source": old["source"],
                "field_path": "value",
                "field_index": 0,
                "start": 0,
                "end": len(old_value),
                "quote": old_value,
            }
        ]
        data["context"].update(
            current_source=current["source"],
            declared_predecessors=[{**old["source"], "identity_reason": None}],
            available_direct_predecessors=[old["source"]],
        )
        if family == "WZDX":
            data["context"].update(
                older_context_status="UNKNOWN",
                context_reason="Authored qualification case supplies no older ancestry evidence",
            )
        packets.append(ResearchPacket.model_validate(data))
    return packets
