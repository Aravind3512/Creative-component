"""Private intake HTTP contracts; no cloud, source, model or research access."""

import json
from datetime import UTC, datetime, timedelta
from uuid import uuid4

import httpx
import pytest

from saferev.operations.demo import authored_observation
from saferev.operations.intake import HostedIntake, IntakeLease, binding_digest
from saferev.operations.vault import BlobRef

URL = "https://abcdefghijklmnopqrst.supabase.co"
KEY = "sb_secret_AUTHORED_TEST"
OBS = authored_observation("WZDX", 1)
BLOB = BlobRef(sha256=OBS.raw_sha256, size=42)
BINDING = binding_digest(OBS, BLOB)
ID = "a" * 64


def lease_value():
    return {
        "id": ID,
        "observation": OBS.model_dump(mode="json"),
        "blob": BLOB.model_dump(),
        "binding_sha256": BINDING,
        "lease": str(uuid4()),
        "expires_at": (datetime.now(UTC) + timedelta(minutes=30)).isoformat(),
        "execution_authorized": False,
    }


def test_enqueue_receipt_binds_source_and_uses_only_operator_rpc():
    calls = []

    def handler(request):
        calls.append(request)
        assert request.method == "POST"
        assert request.url.path == "/rest/v1/rpc/saferev_enqueue_intake_v1"
        assert request.headers["apikey"] == KEY
        payload = json.loads(request.content)
        assert payload["p_binding"] == BINDING and payload["p_blob"] == BLOB.model_dump()
        return httpx.Response(
            200,
            json={
                "id": ID,
                "binding_sha256": BINDING,
                "duplicate": False,
                "status": "PENDING",
                "seen_count": 1,
                "last_collected_at": OBS.collected_at.isoformat(),
            },
        )

    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        result = HostedIntake(URL, KEY, client=client).enqueue(OBS, BLOB)
    assert result.id == ID and not result.duplicate and len(calls) == 1


def test_claim_and_release_do_not_grant_execution():
    claimed = lease_value()
    calls = []

    def handler(request):
        calls.append(request)
        if request.url.path.endswith("saferev_claim_intake_v1"):
            assert json.loads(request.content) == {"p_limit": 1}
            return httpx.Response(200, json=[claimed])
        assert request.url.path.endswith("saferev_release_intake_v1")
        assert json.loads(request.content) == {"p_id": ID, "p_lease": claimed["lease"]}
        return httpx.Response(200, json={"released": ID})

    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        intake = HostedIntake(URL, KEY, client=client)
        item = intake.claim(limit=1)[0]
        assert item.execution_authorized is False
        intake.release(item)
    assert len(calls) == 2


@pytest.mark.parametrize("corruption", ["source", "raw", "permit", "duplicate", "too_many"])
def test_forged_or_oversized_claim_cannot_escape_validation(corruption):
    value = lease_value()
    if corruption == "source":
        value["observation"]["fields"]["event_status"] = "UNBOUND"
    elif corruption == "raw":
        value["blob"]["sha256"] = "f" * 64
    elif corruption == "permit":
        value["execution_authorized"] = True
    response = [value, value] if corruption in {"duplicate", "too_many"} else [value]
    with (
        httpx.Client(
            transport=httpx.MockTransport(lambda _: httpx.Response(200, json=response))
        ) as client,
        pytest.raises(ValueError),
    ):
        HostedIntake(URL, KEY, client=client).claim(limit=1 if corruption == "too_many" else 2)


@pytest.mark.parametrize("limit", [0, 21, True, "20"])
def test_invalid_claim_bound_refused_before_network(limit):
    def forbidden(request):
        raise AssertionError("No network allowed")

    with (
        httpx.Client(transport=httpx.MockTransport(forbidden)) as client,
        pytest.raises(ValueError),
    ):
        HostedIntake(URL, KEY, client=client).claim(limit=limit)


def test_bad_raw_reference_and_oversized_source_refused_before_network():
    def forbidden(request):
        raise AssertionError("No network allowed")

    with httpx.Client(transport=httpx.MockTransport(forbidden)) as client:
        intake = HostedIntake(URL, KEY, client=client)
        with pytest.raises(ValueError):
            intake.enqueue(OBS, BLOB.model_copy(update={"sha256": "b" * 64}))
        oversized = OBS.model_copy(update={"scope": {str(i): "漢" * 20000 for i in range(10)}})
        with pytest.raises(ValueError, match="byte bound"):
            intake.enqueue(oversized, BLOB)


def test_lost_rpc_ack_does_not_retry():
    calls = []

    def handler(request):
        calls.append(request)
        raise httpx.ReadTimeout("Authored timeout", request=request)

    with (
        httpx.Client(transport=httpx.MockTransport(handler)) as client,
        pytest.raises(httpx.ReadTimeout),
    ):
        HostedIntake(URL, KEY, client=client).enqueue(OBS, BLOB)
    assert len(calls) == 1


def test_wrong_enqueue_and_release_acknowledgments_fail():
    replies = [
        {
            "id": ID,
            "binding_sha256": "b" * 64,
            "duplicate": False,
            "status": "PENDING",
            "seen_count": 1,
            "last_collected_at": OBS.collected_at.isoformat(),
        },
        {"released": "b" * 64},
    ]
    with httpx.Client(
        transport=httpx.MockTransport(lambda _: httpx.Response(200, json=replies.pop(0)))
    ) as client:
        intake = HostedIntake(URL, KEY, client=client)
        with pytest.raises(ValueError, match="exact source"):
            intake.enqueue(OBS, BLOB)
        with pytest.raises(ValueError, match="exact intake"):
            intake.release(IntakeLease.model_validate(lease_value()))


def test_no_constructor_request_and_no_public_credential(monkeypatch):
    def forbidden(*args, **kwargs):
        raise AssertionError("No client construction allowed")

    monkeypatch.setattr(httpx.Client, "__init__", forbidden)
    HostedIntake(URL, KEY)
    with pytest.raises(PermissionError):
        HostedIntake(URL, "sb_publishable_PUBLIC")


def test_inspection_is_exact_and_unknown_record_fails():
    response = {
        "id": ID,
        "status": "PENDING",
        "seen_count": 2,
        "last_collected_at": OBS.collected_at.isoformat(),
        "expires_at": None,
    }
    with httpx.Client(
        transport=httpx.MockTransport(lambda _: httpx.Response(200, json=response))
    ) as client:
        intake = HostedIntake(URL, KEY, client=client)
        assert intake.inspect(ID).seen_count == 2
        with pytest.raises(ValueError):
            intake.inspect("unsafe")
        with pytest.raises(ValueError, match="different"):
            intake.inspect("b" * 64)
