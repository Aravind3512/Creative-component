"""Four clearly authored source fixtures and a source-derived deterministic walkthrough."""

import argparse
import hashlib
import json
from pathlib import Path

from saferev.claim_contract import ClaimAssessment, Family, ScopedClaim, SourceDocument
from saferev.research_contract import (
    Method,
    ResearchPacket,
    ResearchPermit,
    canonical,
    catalog_hash,
    digest,
    implementation_pin,
)
from saferev.research_model import RawSink
from saferev.research_store import ResearchStore
from saferev.research_worker import run_worker

FAMILIES: tuple[Family, ...] = ("NWS", "IPAWS", "GTFS_RT", "WZDX")


def _claim(document: SourceDocument, claim_id: str) -> ScopedClaim:
    fields = {f.field_path: f.text for f in document.fields}
    return ScopedClaim.model_validate(
        {
            "contract_version": "scoped-claim-v1",
            "claim_id": claim_id,
            "entity": fields["entity"],
            "predicate": fields["predicate"],
            "value": fields["value"],
            "active": True,
            "geography": json.loads(fields["geography"]),
            "affected_scope": json.loads(fields["affected_scope"]),
            "validity_periods": [
                {
                    "start": {"status": "KNOWN", "instant": fields["start_date"], "reason": None},
                    "end": {"status": "KNOWN", "instant": fields["end_date"], "reason": None},
                }
            ],
            "source": document.source,
            "citations": [
                {
                    "source": document.source,
                    "field_path": "value",
                    "field_index": 0,
                    "start": 0,
                    "end": len(fields["value"]),
                    "quote": fields["value"],
                }
            ],
        }
    )


def fixture_packet(family: Family) -> ResearchPacket:
    documents = []
    for version, value in (("1", "CLOSED"), ("2", "OPEN")):
        fields = {
            "entity": f"AUTHORED-{family}-ZONE-A",
            "predicate": "access_status",
            "value": value,
            "geography": canonical(
                {
                    "status": "KNOWN",
                    "identifiers": [
                        {"namespace": "authored-zone", "identifier": "A", "kind": "geography"}
                    ],
                    "description": None,
                    "reason": None,
                }
            ).decode(),
            "affected_scope": canonical(
                {
                    "status": "NOT_APPLICABLE",
                    "identifiers": [],
                    "reason": "Authored fixture explicitly applies to the whole zone",
                }
            ).decode(),
            "id": f"{family}-authored-event",
            "start_date": "2026-10-16T00:00:00Z",
            "end_date": "2026-10-17T00:00:00Z",
        }
        raw = canonical(fields)
        documents.append(
            SourceDocument.model_validate(
                {
                    "source": {
                        "family": family,
                        "provider_id": "AUTHORED-FIXTURE",
                        "message_id": f"{family}-authored-event",
                        "version_id": version,
                        "raw_sha256": hashlib.sha256(raw).hexdigest(),
                    },
                    "fields": [
                        {"field_path": k, "field_index": 0, "text": v} for k, v in fields.items()
                    ],
                }
            )
        )
    old, current = documents
    reference = {**old.source.model_dump(), "identity_reason": None}
    return ResearchPacket.model_validate(
        {
            "material_kind": "AUTHORED_FIXTURE",
            "context": {
                "relation": "UPDATE",
                "current_source": current.source,
                "header_only": False,
                "declared_predecessors": [reference],
                "available_direct_predecessors": [old.source],
                "missing_direct_predecessors": [],
                "missing_older_predecessors": [],
                "older_context_status": "COMPLETE",
                "context_reason": None,
            },
            "documents": documents,
            "prior_claims": [_claim(old, f"authored-{family}-access")],
            "prior_inventory_complete": True,
            "inventory_reason": None,
        }
    )


def make_permit(
    packet: ResearchPacket, catalog_id: str, method: Method, configuration: dict[str, object]
) -> ResearchPermit:
    return ResearchPermit(
        purpose="LOCAL_RESEARCH",
        catalog_id=catalog_id,
        packet_sha256=digest(packet.model_dump(mode="json")),
        expected_state_sha256=catalog_hash(packet.prior_claims),
        method=method,
        implementation_sha256=implementation_pin(),
        model_config_sha256=digest(configuration),
        allow_apply=method in {"direct", "structured"},
    )


class AuthoredGateway:
    """Executable fixture adapter, never a model/reference/accuracy measurement.

    The mapping below is limited to fixture-schema-v1. It is not applied to real feeds.
    """

    def configuration(self) -> dict[str, object]:
        return {
            "provider": "authored-deterministic-fixture",
            "version": "fixture-schema-v1",
            "implementation_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        }

    def generate(
        self,
        stage: str,
        payload: dict[str, object],
        schema: dict[str, object],
        *,
        timeout: float,
        raw_sink: RawSink,
    ) -> object:
        packet = ResearchPacket.model_validate(payload["packet"])
        if packet.material_kind != "AUTHORED_FIXTURE":
            raise PermissionError("Authored gateway cannot interpret real source data")
        current = next(d for d in packet.documents if d.source == packet.context.current_source)
        old = packet.prior_claims[0] if packet.prior_claims else None
        claim_id = old.claim_id if old else f"authored-{current.source.family}-access"
        new = _claim(current, claim_id)
        if stage == "extract":
            result: dict[str, object] = {
                "claims": [new.model_dump(mode="json")],
                "complete": True,
                "reason": "Authored fixture-schema-v1 mapping only",
            }
        elif stage in {"direct", "propose"}:
            blocked = (
                packet.context.missing_direct_predecessors
                or packet.context.header_only
                or packet.context.older_context_status != "COMPLETE"
                or not packet.prior_inventory_complete
            )
            operation = "ADD" if old is None else "CONFIRM" if old.value == new.value else "REPLACE"
            result = {
                "contract_version": "claim-assessment-v1",
                "decision": "NOT_ASSESSED"
                if packet.context.header_only
                else "DEFER"
                if blocked
                else "APPLY",
                "context": packet.context.model_dump(mode="json"),
                "lifecycle": {
                    "action": "CANCEL_REFERENCED_ALERT"
                    if packet.context.relation == "CANCEL"
                    else "NONE",
                    "referenced_sources": [
                        r.model_dump(mode="json") for r in packet.context.declared_predecessors
                    ]
                    if packet.context.relation == "CANCEL"
                    else [],
                    "reason": "Authored declared lifecycle only",
                },
                "operations": []
                if blocked
                else [
                    {
                        "operation": operation,
                        "expected_claim": old.model_dump(mode="json") if old else None,
                        "proposed_claim": new.model_dump(mode="json")
                        if operation != "CONFIRM"
                        else None,
                        "support": {
                            "statement": "Authored explicit status field",
                            "citations": [c.model_dump(mode="json") for c in new.citations],
                            "semantic_status": "NOT_EVALUATED",
                        },
                    }
                ],
                "no_change_evidence": [],
                "reason": "Authored fixture mapping",
                "execution_authorized": False,
            }
        elif stage == "review":
            assessment = ClaimAssessment.model_validate(payload["assessment"])
            supported = all(
                o.proposed_claim is None or o.proposed_claim == new for o in assessment.operations
            )
            result = {
                "assessment_sha256": payload["assessment_sha256"],
                "verdict": "SUPPORTED" if supported else "UNSUPPORTED",
                "reason": "Compared with explicit authored current fields",
                "limitations": "Deterministic correlated fixture check, not semantic accuracy",
            }
        else:
            raise ValueError("Unknown fixture stage")
        raw_sink(canonical(result))
        return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        type=Path,
        required=True,
        help="New evidence folder; existing output is never overwritten",
    )
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    store = ResearchStore(args.output / "research.sqlite")
    gateway = AuthoredGateway()
    rows = []
    methods: tuple[Method, ...] = (
        "preserve-all",
        "metadata-only",
        "direct",
        "structured",
        "replace-all-offline",
    )
    for family in FAMILIES:
        packet = fixture_packet(family)
        (args.output / f"{family}_packet.json").write_bytes(
            canonical(packet.model_dump(mode="json"))
        )
        for method in methods:
            catalog_id = f"{family}-{method}"
            store.create_catalog(catalog_id, packet.prior_claims)
            job_id = store.enqueue(
                packet, make_permit(packet, catalog_id, method, gateway.configuration())
            )
            run_worker(store, gateway, max_seconds=15)
            rows.append(
                {
                    "family": family,
                    "method": method,
                    "job_id": job_id,
                    "status": store.job(job_id).status,
                }
            )
    (args.output / "walkthrough.json").write_bytes(
        canonical(
            {
                "material": "AUTHORED_FIXTURES_ONLY",
                "semantic_accuracy": "NOT_MEASURED",
                "jobs": rows,
            }
        )
    )
    print(json.dumps(rows, indent=2))


if __name__ == "__main__":
    main()
