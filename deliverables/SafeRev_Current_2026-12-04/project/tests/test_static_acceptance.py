"""Pinned static context acceptance with mock acquisitions and temporary feeds."""

import hashlib
import io
import json
import zipfile
from datetime import UTC, datetime, timedelta
from pathlib import Path

import httpx
import pytest
from google.transit import gtfs_realtime_pb2 as g

from saferev.capture_worker import CaptureConfig, CaptureWorker, FeedConfig
from saferev.fresh_intake import ENDPOINTS
from saferev.group_registry import GroupRegistry
from saferev.static_acceptance import assess_static_context
from saferev.static_context import acquire_static_context

NOW = datetime(2026, 10, 14, 1, 30, tzinfo=UTC)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path, value):
    path.write_text(json.dumps(value))
    return {"path": str(path), "sha256": sha(path)}


def setup(tmp_path, version="fixture-version", family="GTFS_RT"):
    output = io.BytesIO()
    with zipfile.ZipFile(output, "w") as z:
        z.writestr(
            "feed_info.txt",
            "feed_id,feed_version,feed_start_date,feed_end_date,feed_publisher_name\nfixture-id,fixture-version,20261001,20261101,MBTA\n",
        )
        z.writestr(
            "linked_datasets.txt",
            "url,service_alerts,authentication_type\nhttps://cdn.mbta.com/realtime/Alerts.pb,1,0\n",
        )
        z.writestr("routes.txt", "route_id\nfixture\n")
    approved = tmp_path / "approved.json"
    approved.write_bytes(
        Path(
            "outputs/collection_context_v1/static_context_acquisition_card_approved.json"
        ).read_bytes()
    )
    folder = tmp_path / "static"
    with httpx.Client(
        transport=httpx.MockTransport(lambda r: httpx.Response(200, content=output.getvalue()))
    ) as client:
        result = acquire_static_context(
            approved,
            expected_card_sha256=sha(approved),
            store=folder,
            client=client,
            clock=lambda: NOW,
        )
    card = {
        "version": "static-acceptance-v1",
        "acquisition_card": {"path": str(approved), "sha256": sha(approved)},
        "acquisition_result": {
            "path": str(folder / "result.json"),
            "sha256": sha(folder / "result.json"),
        },
        "static_zip": {"path": result["raw_path"], "sha256": result["raw_sha256"]},
        "dataset_id": "fixture-id",
        "feed_version": "fixture-version",
        "realtime_endpoint": "https://cdn.mbta.com/realtime/Alerts.pb",
        "valid_from": (NOW + timedelta(minutes=10)).isoformat(),
        "valid_until": (NOW + timedelta(hours=4)).isoformat(),
        "rule": "EXPLICIT_REALTIME_VERSION_MATCH_ONLY",
    }
    context = tmp_path / "context.json"
    write(context, card)
    feed = g.FeedMessage()
    feed.header.gtfs_realtime_version = "2.0"
    feed.header.timestamp = int((NOW + timedelta(minutes=30)).timestamp())
    if version is not None:
        feed.header.feed_version = version
    entity = feed.entity.add(id="fixture")
    entity.alert.header_text.translation.add(text="synthetic", language="en")
    entity.alert.description_text.translation.add(text="synthetic", language="en")
    entity.alert.informed_entity.add(route_id="r")
    store = tmp_path / "capture"
    config = CaptureConfig(
        cohort_id="fixture",
        starts_at=NOW,
        ends_at=NOW + timedelta(hours=5),
        live_enabled=True,
        feeds=[
            FeedConfig(
                family=f,
                publisher="fixture",
                stream_id=f,
                endpoint=url,
                raw_format="pb" if f == "GTFS_RT" else "json",
                spec_context="fixture",
            )
            for f, url in ENDPOINTS.items()
        ],
    )
    worker = CaptureWorker(config, store)
    with httpx.Client(
        transport=httpx.MockTransport(
            lambda r: httpx.Response(200, content=feed.SerializeToString())
        )
    ) as client:
        receipts = worker.cycle(client, clock=lambda: NOW + timedelta(minutes=30))
    attempt = str(receipts[list(ENDPOINTS).index(family)]["attempt"])
    registry = GroupRegistry(tmp_path / "events.jsonl")
    return context, card, store, attempt, registry


def assess(f):
    context, _, store, attempt, registry = f
    return assess_static_context(
        context,
        expected_card_sha256=sha(context),
        store=store,
        attempt_id=attempt,
        expected_config_sha256=sha(store / "config.json"),
        registry=registry,
        actor="test",
        session="fixture",
    )


def test_matching_version_has_bound_scope_without_assignment(tmp_path):
    f = setup(tmp_path)
    before = {
        p: p.read_bytes()
        for root in (tmp_path / "static", f[2])
        for p in root.rglob("*")
        if p.is_file()
    }
    result = assess(f)
    assert result.status == "COMPATIBLE_EXPLICIT_VERSION" and not result.issues
    assert result.scope.proof == "REALTIME_VERSION_MATCH"
    assert result.metadata_members_verified == 3
    assert result.benchmark_eligibility == "NOT_ASSESSED" and not result.automatic_assignment
    assert all(e.kind == "ACCESS" for e in f[4].events())
    assert all(p.read_bytes() == data for p, data in before.items())


@pytest.mark.parametrize(
    "version,issue",
    [(None, "REALTIME_VERSION_PROOF_UNSATISFIED"), ("other", "STATIC_VERSION_MISMATCH")],
)
def test_versionless_or_mismatched_feed_remains_blocked(tmp_path, version, issue):
    result = assess(setup(tmp_path, version))
    assert result.status == "BLOCKED" and result.scope is None and issue in result.issues


def test_wrong_realtime_family_blocked(tmp_path):
    result = assess(setup(tmp_path, family="NWS"))
    assert result.issues == ["REALTIME_STREAM_NOT_GTFS_MBTA"]


def test_pre_acquisition_window_rejected(tmp_path):
    f = setup(tmp_path)
    f[1]["valid_from"] = (NOW - timedelta(hours=1)).isoformat()
    write(f[0], f[1])
    with pytest.raises(ValueError, match="backfill"):
        assess(f)


def test_capture_outside_pinned_window_blocked(tmp_path):
    f = setup(tmp_path)
    f[1]["valid_until"] = (NOW + timedelta(minutes=20)).isoformat()
    write(f[0], f[1])
    assert assess(f).issues == ["REALTIME_CAPTURE_OUTSIDE_CONTEXT_WINDOW"]


def test_static_identity_mismatch_rejected(tmp_path):
    f = setup(tmp_path)
    f[1]["dataset_id"] = "other"
    write(f[0], f[1])
    with pytest.raises(ValueError, match="dataset/version"):
        assess(f)


def test_tampered_zip_rejected(tmp_path):
    f = setup(tmp_path)
    Path(f[1]["static_zip"]["path"]).write_bytes(b"tampered")
    with pytest.raises(ValueError, match="digest mismatch"):
        assess(f)


def test_tampered_acquisition_result_rejected(tmp_path):
    f = setup(tmp_path)
    Path(f[1]["acquisition_result"]["path"]).write_bytes(b"{}")
    with pytest.raises(ValueError, match="digest mismatch"):
        assess(f)


def test_rehashed_but_false_metadata_still_rejected(tmp_path):
    f = setup(tmp_path)
    path = Path(f[1]["acquisition_result"]["path"])
    result = json.loads(path.read_bytes())
    result["metadata"]["static_identity"]["feed_id"] = "invented"
    f[1]["acquisition_result"] = write(path, result)
    write(f[0], f[1])
    with pytest.raises(ValueError, match="original ZIP"):
        assess(f)


def test_pin_failure_is_logged_before_loading(tmp_path):
    f = setup(tmp_path)
    with pytest.raises(ValueError, match="digest mismatch"):
        assess_static_context(
            f[0],
            expected_card_sha256="a" * 64,
            store=f[2],
            attempt_id=f[3],
            expected_config_sha256=sha(f[2] / "config.json"),
            registry=f[4],
            actor="test",
            session="fixture",
        )
    assert f[4].events()[-1].kind == "ACCESS"


@pytest.mark.parametrize(
    "field,value",
    [
        ("valid_from", "2026-10-14T01:40:00"),
        ("valid_until", "2026-10-22T00:00:00+00:00"),
        ("valid_until", "2026-10-14T08:00:00+03:00"),
    ],
)
def test_naive_overlong_and_non_utc_windows_rejected(tmp_path, field, value):
    f = setup(tmp_path)
    f[1][field] = value
    write(f[0], f[1])
    with pytest.raises(ValueError):
        assess(f)


def test_static_date_boundary_not_inferred_as_utc_validity(tmp_path):
    f = setup(tmp_path)
    f[1]["valid_from"] = "2026-11-01T00:00:00+00:00"
    f[1]["valid_until"] = "2026-11-01T01:00:00+00:00"
    write(f[0], f[1])
    with pytest.raises(ValueError, match="boundary margin"):
        assess(f)


def test_static_symlink_cannot_substitute_for_original_object(tmp_path):
    f = setup(tmp_path)
    original = Path(f[1]["static_zip"]["path"])
    replacement = original.with_name("replacement")
    replacement.write_bytes(original.read_bytes())
    original.unlink()
    original.symlink_to(replacement)
    with pytest.raises(ValueError):
        assess(f)


def test_capture_failure_still_blocks_matching_header(tmp_path):
    import sqlite3

    f = setup(tmp_path)
    with sqlite3.connect(f[2] / "captures.sqlite") as db:
        db.execute("UPDATE attempts SET status=?, http_status=? WHERE id=?", ("FAILED", 503, f[3]))
    result = assess(f)
    assert result.status == "BLOCKED" and result.scope is None
    assert "ATTEMPT_FAILED" in result.issues


def test_approved_receipt_time_cannot_be_rewritten_to_fit(tmp_path):
    f = setup(tmp_path)
    path = Path(f[1]["acquisition_result"]["path"])
    value = json.loads(path.read_bytes())
    value["started_at"] = "2026-10-14T00:00:00+00:00"
    f[1]["acquisition_result"] = write(path, value)
    write(f[0], f[1])
    with pytest.raises(ValueError, match="approved window"):
        assess(f)
