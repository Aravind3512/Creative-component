"""Two-stage operational coordinator; authored control is never live inference."""

from datetime import UTC, datetime
from typing import Protocol

from saferev.operations.contracts import Annotation, Verification, WorkItem
from saferev.operations.domain import check_annotation, expected_partition
from saferev.operations.store import OperationalLedger
from saferev.research_contract import canonical, digest
from saferev.research_model import RawSink


class Gateway(Protocol):
    def configuration(self) -> dict[str, object]: ...

    def generate(self, stage: str, payload: dict[str, object], sink: RawSink) -> object: ...


class AuthoredControl:
    """Clearly marked deterministic fixture control, restricted to authored material."""

    def configuration(self) -> dict[str, object]:
        return {"provider": "AUTHORED_CONTROL", "simulation": True}

    def generate(self, stage: str, payload: dict[str, object], sink: RawSink) -> object:
        item = WorkItem.model_validate(payload["item"])
        if item.observation.material != "AUTHORED":
            raise PermissionError("Authored control cannot judge captured real evidence")
        if stage == "annotation":
            value = expected_partition(item).model_dump(mode="json")
        elif stage == "verification":
            value = Verification(
                annotation_sha256=str(payload["annotation_sha256"]),
                verdict="SUPPORTED",
                reason="Authored software control only; no semantic accuracy claim",
            ).model_dump(mode="json")
        else:
            raise ValueError("Unknown operational stage")
        sink(canonical(value))
        return value


def process_item(
    store: OperationalLedger, item: WorkItem, gateway: Gateway, *, allow_apply: bool
) -> None:
    """Retain stage outputs, withhold annotation reasoning from verification, then CAS.

    Host allow_apply is an external coordinator input, never read from model output.
    Actual capture inference is deliberately disabled until a versioned qualified
    runtime/approval admission is implemented; callable custom gateways cannot bypass it.
    """
    if (
        item.observation.material != "AUTHORED"
        or gateway.configuration().get("simulation") is not True
    ):
        raise PermissionError("Actual operational inference requires qualified runtime admission")

    def stage_call(stage: str, candidate: Annotation | None = None) -> Annotation | Verification:
        # The private lease is not model input. A neutral value keeps the authored
        # contract shape; the reservation remains bound to the real host lease.
        presented = {**item.model_dump(mode="json"), "lease": "HOST_ONLY"}
        payload: dict[str, object] = {"item": presented}
        if candidate is not None:
            payload.update(
                candidate=candidate.model_dump(mode="json", exclude={"reason"}),
                annotation_sha256=digest(candidate.model_dump(mode="json")),
            )
        request: dict[str, object] = {
            "stage": stage,
            "payload": payload,
            "configuration": gateway.configuration(),
        }
        saved = store.artifact(item, stage, request)
        schema = Annotation if stage == "annotation" else Verification
        if saved is not None:
            return schema.model_validate(saved)
        store.reserve(item, stage, request)
        complete = False
        try:
            result = gateway.generate(stage, payload, lambda b: store.append_raw(item, stage, b))
            # Authored control is synchronous and returns only after its complete
            # response. Real backends need independent envelope/completion evidence.
            complete = True
            value = schema.model_validate(result)
            if isinstance(value, Annotation):
                check_annotation(item, value)
            store.finish_stage(item, stage, value.model_dump(mode="json"), complete=True)
            return value
        except Exception:
            store.finish_stage(item, stage, None, complete=complete)
            raise

    try:
        annotation = Annotation.model_validate(stage_call("annotation"))
        verification = Verification.model_validate(stage_call("verification", annotation))
        store.complete(
            item, annotation, verification, allow_apply=allow_apply, now=datetime.now(UTC)
        )
    except Exception:
        store.fail(item)
        raise
