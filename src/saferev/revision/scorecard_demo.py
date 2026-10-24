"""Inspectable authored outcome examples; no inference, replay or study dispatch."""

import argparse
from pathlib import Path

from saferev.claim_contract import Family, ScopedClaim
from saferev.research_demo import FAMILIES
from saferev.revision.demo import Scenario, authored_comparison
from saferev.revision.scorecard import (
    AuthoredCase,
    OutcomeScorecard,
    RecordedOutcome,
    build_scorecard_report,
    score_outcomes,
)

DEMO_PROFILES = (
    "Expected outcomes",
    "Preserve everything",
    "Change unaffected claim",
    "Rejected / failed / pending",
)


def demo_inputs(family: Family, profile: str) -> tuple[list[AuthoredCase], list[RecordedOutcome]]:
    if family not in FAMILIES or profile not in DEMO_PROFILES:
        raise ValueError("Unknown authored source family or outcome profile")
    cases: list[AuthoredCase] = []
    outcomes: list[RecordedOutcome] = []
    scenarios: tuple[Scenario, ...] = ("Changed value", "Unchanged update", "Missing older context")
    for index, scenario in enumerate(scenarios):
        comparison = authored_comparison(family, scenario)[1]
        prior = comparison.packet.prior_claims
        expected = comparison.current_extraction.claims if index == 0 else prior
        case = AuthoredCase(
            case_id=f"authored-{family}-{index + 1}",
            title=scenario,
            prior=prior,
            expected=expected,
            expected_decision=("APPLY" if index == 0 else "PRESERVE" if index == 1 else "DEFER"),
        )
        cases.append(case)
        intended = [claim.model_copy(deep=True) for claim in expected]
        recorded = [claim.model_copy(deep=True) for claim in expected]
        decision = case.expected_decision
        if profile == "Preserve everything":
            decision = "PRESERVE"
            intended = [claim.model_copy(deep=True) for claim in prior]
            recorded = [claim.model_copy(deep=True) for claim in prior]
        elif profile in {"Change unaffected claim", "Rejected / failed / pending"} and index == 0:
            data = intended[1].model_dump()
            data["value"] = "REMOVED"
            intended[1] = ScopedClaim.model_validate(data)
            recorded = [claim.model_copy(deep=True) for claim in intended]
        if profile == "Rejected / failed / pending":
            if index == 2:
                continue  # The scheduled case stays visible as NOT_RUN, never silently dropped.
            outcomes.append(
                RecordedOutcome(
                    case_id=case.case_id,
                    status="REJECTED" if index == 0 else "FAILED",
                    decision=decision if index == 0 else None,
                    intended_after=intended if index == 0 else None,
                    recorded_after=prior if index == 0 else None,
                    reason="Authored rejection; original catalog retained"
                    if index == 0
                    else "Authored failure; after-state was not measured",
                )
            )
            continue
        outcomes.append(
            RecordedOutcome(
                case_id=case.case_id,
                status="COMPLETED",
                decision=decision,
                intended_after=intended,
                recorded_after=recorded,
                reason="Developer-authored outcome snapshot; no model or executor ran",
            )
        )
    return cases, outcomes


def demo_scorecard(family: Family, profile: str) -> OutcomeScorecard:
    cases, outcomes = demo_inputs(family, profile)
    return score_outcomes(profile, cases, outcomes)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--family", choices=FAMILIES, default="WZDX")
    parser.add_argument("--profile", choices=DEMO_PROFILES, default="Preserve everything")
    parser.add_argument("--format", choices=("markdown", "json"), default="markdown")
    parser.add_argument(
        "--output", type=Path, help="New file only; existing evidence is never overwritten"
    )
    args = parser.parse_args()
    result = demo_scorecard(args.family, args.profile)
    payload = (
        result.model_dump_json(indent=2)
        if args.format == "json"
        else build_scorecard_report(result)
    )
    if args.output is None:
        print(payload)
    else:
        with args.output.open("x", encoding="utf-8") as handle:
            handle.write(payload + ("\n" if args.format == "json" else ""))
        print(str(args.output))


if __name__ == "__main__":
    main()
