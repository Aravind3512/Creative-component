"""One qualified, source-bound WZDx presentation result; no research study claim."""

import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Literal

from saferev.claim_contract import Checksum, ContractModel
from saferev.operations.collection import prepare_batch
from saferev.operations.contracts import (
    Annotation,
    Observation,
    PublicSnapshot,
    Verification,
    WorkItem,
)
from saferev.operations.demo import authored_observation
from saferev.operations.domain import check_annotation, verify_raw_observation
from saferev.operations.finite_model import (
    CASES,
    FiniteCallLedger,
    FiniteDemoPlan,
    PinnedOllama,
    qualify_case,
)
from saferev.operations.model_io import ResponseFailure, Stage, build_request
from saferev.operations.publication import write_snapshot
from saferev.operations.store import OperationalStore
from saferev.research_contract import digest


class FiniteApproval(ContractModel):
    version: Literal["finite-presentation-approval-v1"] = "finite-presentation-approval-v1"
    plan_sha256: Checksum
    mode: Literal["QUALIFY_AND_ONE_WZDX_PAIR"]


def _sha(path: Path) -> str:
    if path.is_symlink() or not path.is_file():
        raise ValueError("Regular finite input file required")
    return hashlib.sha256(path.read_bytes()).hexdigest()


def admitted_plan(plan_path: Path, approval_path: Path) -> FiniteDemoPlan:
    plan = FiniteDemoPlan.model_validate_json(plan_path.read_bytes())
    approval = FiniteApproval.model_validate_json(approval_path.read_bytes())
    if approval.plan_sha256 != digest(plan.model_dump(mode="json")):
        raise PermissionError("Exact finite plan approval differs")
    if datetime.now(UTC) >= plan.ends_at:
        raise PermissionError("Finite presentation admission expired")
    return plan


def qualification_item(case: str) -> WorkItem:
    if case not in CASES:
        raise ValueError("Unknown qualification case")
    observation = authored_observation("WZDX", 2)
    prior = authored_observation("WZDX", 1).fields
    blockers: list[str] = []
    prior_scope = observation.scope
    if case == "preserved":
        prior = observation.fields
    elif case == "missing_context":
        blockers = ["Earlier context is missing"]
    elif case == "scope_mismatch":
        blockers = ["Source geography/affected scope changed"]
        prior_scope = {"geometry": "AUTHORED-DIFFERENT-GEOMETRY"}
    return WorkItem(
        job_id=digest(["QUALIFICATION", case]),
        entity_key=observation.native_key,
        observation=observation,
        prior=prior,
        prior_sha256=digest(prior),
        prior_scope=prior_scope,
        blockers=blockers,
        lease="QUALIFICATION_ONLY",
    )


def qualify(plan: FiniteDemoPlan, binary: Path, ledger: FiniteCallLedger) -> dict[str, object]:
    if ledger.plan != plan:
        raise ValueError("Qualification ledger uses another finite plan")
    runtime = PinnedOllama(plan, binary)
    for case in CASES:
        qualify_case(qualification_item(case), case, runtime, ledger)
    if not ledger.qualified():
        raise ValueError("Finite qualification did not pass")
    return ledger.receipt()


def read_certified_pair(
    plan: FiniteDemoPlan, certificate_path: Path, packet_path: Path
) -> tuple[tuple[Observation, bytes], tuple[Observation, bytes]]:
    """Use only two previously disclosed views named by the bounded certificate."""
    if _sha(certificate_path) != plan.pair_certificate_sha256:
        raise ValueError("Pair certificate bytes differ from plan")
    if _sha(packet_path) != plan.pair_packet_sha256:
        raise ValueError("Development packet bytes differ from plan")
    certificate = json.loads(certificate_path.read_bytes())
    packet = json.loads(packet_path.read_bytes())
    if (
        certificate.get("version") != "wzdx-bounded-development-pair-v1"
        or certificate.get("eligible_for_bounded_development_assessment") is not True
        or certificate.get("prepared_sha256") != digest(packet)
        or packet.get("version") != "wzdx-prepared-development-packet-v1"
    ):
        raise ValueError("Selected source pair lacks exact bounded certificate")
    admissions = packet.get("admissions")
    views = certificate.get("source_view_sha256")
    ordered = certificate.get("ordered_observations")
    if (
        not isinstance(admissions, list)
        or len(admissions) != 2
        or not isinstance(views, list)
        or len(views) != 2
        or not isinstance(ordered, list)
        or len(ordered) != 6
    ):
        raise ValueError("Expected exactly two certified source views")
    result: list[tuple[Observation, bytes]] = []
    for admission, view_sha, witness in zip(
        admissions, views, (ordered[0], ordered[2]), strict=True
    ):
        if not isinstance(admission, dict) or not isinstance(witness, dict):
            raise ValueError("Malformed selected admission")
        view = admission.get("view")
        proof = admission.get("proof")
        if not isinstance(view, dict) or not isinstance(proof, dict):
            raise ValueError("Missing selected view/proof")
        data = view.get("data")
        if (
            admission.get("admission_status") != "REGISTERED_DEVELOPMENT_FEATURE"
            or not isinstance(data, str)
            or not isinstance(view_sha, str)
            or hashlib.sha256(data.encode()).hexdigest() != view_sha
            or view.get("derived_sha256") != view_sha
            or proof.get("record_id") != witness.get("record_id")
            or view.get("binding", {}).get("feature_sha256") != witness.get("feature_sha256")
        ):
            raise ValueError("Selected source view differs from certified witness")
        finished = witness.get("finished")
        if not isinstance(finished, str):
            raise ValueError("Missing capture completion clock")
        raw = data.encode()
        batch = prepare_batch(
            "WZDX",
            raw,
            datetime.fromisoformat(finished.replace("Z", "+00:00")),
            limit=1,
            authored=False,
        )
        if len(batch.manifest.rows) != 1 or batch.manifest.rows[0].status != "PREPARED":
            raise ValueError("Certified source view did not prepare exactly one record")
        observation = batch.manifest.rows[0].observation
        if observation is None:
            raise ValueError("Prepared certified view lacks an observation")
        result.append((verify_raw_observation(observation, raw), raw))
    old, new = result
    if (
        old[0].native_key != new[0].native_key
        or old[0].scope != new[0].scope
        or old[0].source_time >= new[0].source_time
        or old[0].blockers
        or new[0].blockers
    ):
        raise ValueError("Certified development pair lacks comparable ordered scope")
    return old, new


def _model_stage(
    store: OperationalStore,
    item: WorkItem,
    stage: Stage,
    runtime: PinnedOllama,
    ledger: FiniteCallLedger,
    candidate: Annotation | None = None,
) -> Annotation | Verification:
    request = build_request(stage, item, runtime.plan.options, candidate=candidate)
    retained_request: dict[str, object] = {
        "plan_sha256": digest(runtime.plan.model_dump(mode="json")),
        "model_request": request,
    }
    if store.artifact(item, stage, retained_request) is not None:
        raise ValueError("One-pair presentation execution never resamples a stage")
    store.reserve(item, stage, retained_request)
    complete = False
    try:
        value = runtime.call(
            item,
            stage,
            ledger,
            "real_wzdx",
            candidate=candidate,
            extra_sink=lambda chunk: store.append_raw(item, stage, chunk),
        )
        complete = True
        if stage == "annotation":
            checked: Annotation | Verification = Annotation.model_validate(value)
            check_annotation(item, Annotation.model_validate(checked))
        else:
            checked = Verification.model_validate(value)
        store.finish_stage(item, stage, checked.model_dump(mode="json"), complete=True)
        return checked
    except Exception as error:
        if isinstance(error, ResponseFailure):
            complete = error.backend_complete
        store.finish_stage(item, stage, None, complete=complete)
        raise


def run_real_pair(
    plan: FiniteDemoPlan,
    binary: Path,
    ledger: FiniteCallLedger,
    certificate_path: Path,
    packet_path: Path,
    database: Path,
    public_path: Path,
) -> PublicSnapshot:
    if ledger.plan != plan:
        raise ValueError("Real pair ledger uses another finite plan")
    if not ledger.qualified():
        raise PermissionError("Actual WZDx call requires completed retained qualification")
    if database.exists() or public_path.exists():
        raise FileExistsError("Presentation run requires new private DB and public output")
    old, new = read_certified_pair(plan, certificate_path, packet_path)
    runtime = PinnedOllama(plan, binary)
    store = OperationalStore.create(database)
    store.seed_wzdx_prior(*old)
    store.ingest(new[0])
    item = store.claim(datetime.now(UTC), family="WZDX")
    if (
        item is None
        or item.observation != new[0]
        or item.prior != old[0].fields
        or item.prior_scope != old[0].scope
        or item.blockers
    ):
        raise ValueError("Claimed model input differs from certified source-derived pair")
    try:
        annotation = Annotation.model_validate(
            _model_stage(store, item, "annotation", runtime, ledger)
        )
        verification = Verification.model_validate(
            _model_stage(store, item, "verification", runtime, ledger, annotation)
        )
        store.complete(item, annotation, verification, allow_apply=True, now=datetime.now(UTC))
    except Exception:
        store.fail(item)
        raise
    snapshot = PublicSnapshot.model_validate(
        store.snapshot(datetime.now(UTC)).model_copy(update={"qualification": "QUALIFIED"})
    )
    write_snapshot(snapshot, public_path)
    return snapshot
