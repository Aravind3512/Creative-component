"""Operational reference ledger/domain checks; no live source, model or reserved data."""

import json
import sqlite3
from datetime import UTC, datetime, timedelta

import pytest

from saferev.operations.contracts import FAMILIES, FIELDS, Annotation, Verification
from saferev.operations.demo import authored_observation, run_demo
from saferev.operations.domain import check_annotation, expected_partition
from saferev.operations.store import OperationalStore
from saferev.operations.worker import AuthoredControl, process_item


@pytest.fixture
def store(tmp_path):
    return OperationalStore.create(tmp_path / "operations.sqlite")


@pytest.mark.parametrize("family", FAMILIES)
def test_all_families_revise_one_field_and_preserve_others(store, family):
    for version in (1, 2):
        store.ingest(authored_observation(family, version))
        item = store.claim(datetime.now(UTC))
        assert item is not None
        process_item(store, item, AuthoredControl(), allow_apply=True)
    records = store.snapshot(datetime.now(UTC)).records
    assert len(records) == 2 and records[0].status == "APPLIED"
    assert len(records[0].changed) == 1
    assert len(records[0].preserved) == len(FIELDS[family]) - 1
    assert not records[0].deferred
    assert all(r.material == "AUTHORED" for r in records)
    before = store.path.read_bytes()
    assert store.claim(datetime.now(UTC)) is None
    assert store.snapshot(datetime.now(UTC)).records == records
    # Empty claim may perform a transaction; it cannot create jobs or model attempts.
    assert store.path.read_bytes() == before


def test_demo_requires_new_path_and_is_reproducible(tmp_path):
    path = tmp_path / "new.sqlite"
    store = run_demo(path)
    assert len(store.snapshot(datetime.now(UTC)).records) == 8
    before = path.read_bytes()
    with pytest.raises(FileExistsError):
        run_demo(path)
    assert path.read_bytes() == before


def test_init_cannot_touch_existing_research_database(tmp_path):
    path = tmp_path / "research.sqlite"
    with sqlite3.connect(path) as db:
        db.execute("CREATE TABLE research_job (id TEXT)")
    before = path.read_bytes()
    with pytest.raises(ValueError, match="foreign"):
        OperationalStore.create(path)
    assert path.read_bytes() == before
    with pytest.raises(ValueError):
        OperationalStore(tmp_path / "missing.sqlite")
    assert not (tmp_path / "missing.sqlite").exists()


@pytest.mark.parametrize("family", FAMILIES)
def test_duplicate_content_clock_only_and_real_reversion(store, family):
    first = authored_observation(family, 1)
    job = store.ingest(first)
    assert job and store.ingest(first) is None
    item = store.claim(datetime.now(UTC))
    process_item(store, item, AuthoredControl(), allow_apply=True)
    if family in {"GTFS", "WZDX"}:
        clock_only = first.model_copy(
            update={
                "source_time": first.source_time + timedelta(minutes=5),
                "collected_at": first.collected_at + timedelta(minutes=5),
            }
        )
        assert store.ingest(clock_only) is None
        second = authored_observation(family, 2)
        store.ingest(second)
        process_item(store, store.claim(datetime.now(UTC)), AuthoredControl(), allow_apply=True)
        reversion = first.model_copy(
            update={
                "source_time": second.source_time + timedelta(minutes=5),
                "collected_at": second.collected_at + timedelta(minutes=5),
            }
        )
        assert store.ingest(reversion) not in (None, job)
    assert len(store.snapshot(datetime.now(UTC)).records) == (
        3 if family in {"GTFS", "WZDX"} else 1
    )


@pytest.mark.parametrize("family", FAMILIES)
def test_changed_scope_and_missing_field_defer_without_clearing_state(store, family):
    store.ingest(authored_observation(family, 1))
    process_item(store, store.claim(datetime.now(UTC)), AuthoredControl(), allow_apply=True)
    second = authored_observation(family, 2)
    second = second.model_copy(update={"scope": {"changed": "Different source scope"}})
    store.ingest(second)
    item = store.claim(datetime.now(UTC))
    assert item.blockers
    process_item(store, item, AuthoredControl(), allow_apply=True)
    result = store.snapshot(datetime.now(UTC)).records[0]
    assert result.status == "DEFERRED" and result.recorded == result.prior
    assert not result.changed and set(result.deferred) == set(FIELDS[family])


def test_unsafe_model_preservation_and_extra_fields_are_rejected(store):
    store.ingest(authored_observation("WZDX", 1))
    item = store.claim(datetime.now(UTC))
    for bad in [
        Annotation(preserved=list(FIELDS["WZDX"]), reason="Wrong preservation"),
        Annotation(changed=["invented"], reason="Invented target"),
        Annotation(changed=["end_date"], reason="Dropped other scheduled judgments"),
    ]:
        with pytest.raises(ValueError):
            check_annotation(item, bad)


def test_verification_excludes_annotation_reason_and_raw_is_bytes(store):
    class Inspecting(AuthoredControl):
        def generate(self, stage, payload, sink):
            if stage == "verification":
                assert "reason" not in payload["candidate"]
                assert payload["item"]["lease"] == "HOST_ONLY"
            return super().generate(stage, payload, sink)

    store.ingest(authored_observation("GTFS", 1))
    process_item(store, store.claim(datetime.now(UTC)), Inspecting(), allow_apply=True)
    with sqlite3.connect(store.path) as db:
        rows = db.execute("SELECT stage,typeof(raw),raw FROM op_attempt").fetchall()
    assert len(rows) == 2 and all(r[1] == "blob" and isinstance(r[2], bytes) and r[2] for r in rows)


def test_rejected_host_permit_cannot_apply_supported_model_output(store):
    store.ingest(authored_observation("NWS", 1))
    process_item(store, store.claim(datetime.now(UTC)), AuthoredControl(), allow_apply=False)
    record = store.snapshot(datetime.now(UTC)).records[0]
    assert record.status == "REJECTED" and record.recorded == {}


def test_interrupted_call_blocks_dispatch_and_retains_partial_raw(store):
    class Interrupted(AuthoredControl):
        def generate(self, stage, payload, sink):
            sink(b'{"partial":')
            raise TimeoutError("SIMULATED interruption")

    store.ingest(authored_observation("NWS", 1))
    item = store.claim(datetime.now(UTC))
    with pytest.raises(TimeoutError):
        process_item(store, item, Interrupted(), allow_apply=True)
    assert store.snapshot(datetime.now(UTC)).records[0].status == "FAILED"
    store.ingest(authored_observation("GTFS", 1))
    with pytest.raises(RuntimeError, match="Unresolved"):
        store.claim(datetime.now(UTC))
    with sqlite3.connect(store.path) as db:
        assert db.execute("SELECT raw FROM op_attempt").fetchone()[0] == b'{"partial":'


def test_lease_recovery_without_attempt_and_no_duplicate_claim(store):
    store.ingest(authored_observation("GTFS", 1))
    now = datetime.now(UTC)
    first = store.claim(now)
    assert store.claim(now) is None
    second = store.claim(now + timedelta(minutes=31))
    assert second.job_id == first.job_id and second.lease != first.lease
    with pytest.raises(ValueError, match="Stale"):
        store.reserve(first, "annotation", {})


def test_completed_annotation_recovers_without_repeating_model_call(store):
    store.ingest(authored_observation("GTFS", 1))
    now = datetime.now(UTC)
    item = store.claim(now)
    annotation = expected_partition(item)
    request = {
        "stage": "annotation",
        "payload": {"item": {**item.model_dump(mode="json"), "lease": "HOST_ONLY"}},
        "configuration": AuthoredControl().configuration(),
    }
    store.reserve(item, "annotation", request)
    store.append_raw(item, "annotation", annotation.model_dump_json().encode())
    store.finish_stage(item, "annotation", annotation.model_dump(mode="json"), complete=True)
    recovered = store.claim(now + timedelta(minutes=31))
    assert recovered.job_id == item.job_id

    class NoRepeat(AuthoredControl):
        def generate(self, stage, payload, sink):
            assert stage == "verification"
            return super().generate(stage, payload, sink)

    process_item(store, recovered, NoRepeat(), allow_apply=True)
    with sqlite3.connect(store.path) as db:
        assert db.execute("SELECT count(*) FROM op_attempt").fetchone()[0] == 2


def test_captured_real_material_cannot_use_authored_model_gateway(store):
    real = authored_observation("GTFS", 1).model_copy(update={"material": "OPERATIONAL_CAPTURE"})
    store.ingest(real)
    item = store.claim(datetime.now(UTC))
    with pytest.raises(PermissionError, match="qualified"):
        process_item(store, item, AuthoredControl(), allow_apply=True)
    with sqlite3.connect(store.path) as db:
        assert db.execute("SELECT count(*) FROM op_attempt").fetchone()[0] == 0


def test_unsupported_verification_keeps_catalog_unchanged(store):
    class Disagrees(AuthoredControl):
        def generate(self, stage, payload, sink):
            if stage == "verification":
                result = Verification(
                    annotation_sha256=payload["annotation_sha256"],
                    verdict="UNSUPPORTED",
                    reason="Authored disagreement",
                )
                sink(result.model_dump_json().encode())
                return result.model_dump(mode="json")
            return super().generate(stage, payload, sink)

    store.ingest(authored_observation("WZDX", 1))
    process_item(store, store.claim(datetime.now(UTC)), Disagrees(), allow_apply=True)
    assert store.snapshot(datetime.now(UTC)).records[0].recorded == {}
    assert store.snapshot(datetime.now(UTC)).records[0].status == "REJECTED"


def test_missing_fields_defer_without_erasing_prior(store):
    first = authored_observation("WZDX", 1)
    store.ingest(first)
    process_item(store, store.claim(datetime.now(UTC)), AuthoredControl(), allow_apply=True)
    second = authored_observation("WZDX", 2)
    second = second.model_copy(
        update={"fields": {k: v for k, v in second.fields.items() if k != "end_date"}}
    )
    store.ingest(second)
    process_item(store, store.claim(datetime.now(UTC)), AuthoredControl(), allow_apply=True)
    record = store.snapshot(datetime.now(UTC)).records[0]
    assert record.deferred == ["end_date"] and not record.changed
    assert record.recorded["end_date"] == first.fields["end_date"]
    assert record.verification == "SUPPORTED"


def test_unresolved_parent_context_propagates_to_cap_child(store):
    parent = authored_observation("NWS", 1).model_copy(update={"blockers": ["Unresolved parent"]})
    store.ingest(parent)
    process_item(store, store.claim(datetime.now(UTC)), AuthoredControl(), allow_apply=True)
    store.ingest(authored_observation("NWS", 2))
    child = store.claim(datetime.now(UTC))
    assert any("predecessor" in b.lower() for b in child.blockers)
    process_item(store, child, AuthoredControl(), allow_apply=True)
    assert store.snapshot(datetime.now(UTC)).records[0].status == "DEFERRED"


def test_final_write_rejects_expired_lease_and_stale_catalog(store):
    from saferev.research_contract import digest

    store.ingest(authored_observation("GTFS", 1))
    now = datetime.now(UTC)
    item = store.claim(now)
    annotation = expected_partition(item)
    review = Verification(
        annotation_sha256=digest(annotation.model_dump(mode="json")),
        verdict="SUPPORTED",
        reason="Authored",
    )
    for stage, result in (("annotation", annotation), ("verification", review)):
        store.reserve(item, stage, {})
        store.append_raw(item, stage, result.model_dump_json().encode())
        store.finish_stage(item, stage, result.model_dump(mode="json"), complete=True)
    with pytest.raises(ValueError, match="expired"):
        store.complete(item, annotation, review, allow_apply=True, now=now + timedelta(minutes=31))
    with sqlite3.connect(store.path) as db:
        db.execute(
            "INSERT INTO op_catalog VALUES(?,?,?,?)",
            (item.entity_key, '{"cause":"CONCURRENT"}', "{}", "a" * 64),
        )
    with pytest.raises(ValueError, match="Stale expected"):
        store.complete(item, annotation, review, allow_apply=True, now=now)
    with sqlite3.connect(store.path) as db:
        assert db.execute("SELECT fields FROM op_catalog").fetchone()[0] == '{"cause":"CONCURRENT"}'


@pytest.mark.parametrize("clock_step", [timedelta(minutes=20), timedelta(microseconds=100)])
def test_late_old_arrival_cannot_reset_source_clock_guard(store, clock_step):
    # After version2 establishes 14:00, an old 13:20 arrival must not make a
    # subsequent 13:40 arrival eligible to replace the already newer state.
    for version in (1, 2):
        observation = authored_observation("WZDX", version)
        observation = observation.model_copy(
            update={"source_time": observation.source_time + timedelta(microseconds=300)}
        )
        store.ingest(observation)
        process_item(store, store.claim(datetime.now(UTC)), AuthoredControl(), allow_apply=True)
    latest = authored_observation("WZDX", 2)
    latest = latest.model_copy(
        update={"source_time": latest.source_time + timedelta(microseconds=300)}
    )
    older = latest.model_copy(
        update={
            "source_time": latest.source_time - 2 * clock_step,
            "collected_at": latest.collected_at + timedelta(hours=1),
            "fields": {**latest.fields, "event_status": "planned"},
        }
    )
    store.ingest(older)
    process_item(store, store.claim(datetime.now(UTC)), AuthoredControl(), allow_apply=True)
    middle = latest.model_copy(
        update={
            "source_time": latest.source_time - clock_step,
            "collected_at": latest.collected_at + timedelta(hours=1, minutes=5),
            "fields": {**latest.fields, "event_status": "closed"},
        }
    )
    store.ingest(middle)
    item = store.claim(datetime.now(UTC))
    assert "Out-of-order source clock" in item.blockers
    process_item(store, item, AuthoredControl(), allow_apply=True)
    record = store.snapshot(datetime.now(UTC)).records[0]
    assert record.status == "DEFERRED" and record.recorded == latest.fields


def test_catalog_scope_is_part_of_expected_state_guard(store):
    first = authored_observation("WZDX", 1)
    store.ingest(first)
    process_item(store, store.claim(datetime.now(UTC)), AuthoredControl(), allow_apply=True)
    store.ingest(authored_observation("WZDX", 2))
    item = store.claim(datetime.now(UTC))

    class ConcurrentScope(AuthoredControl):
        def generate(self, stage, payload, sink):
            result = super().generate(stage, payload, sink)
            if stage == "verification":
                with sqlite3.connect(store.path) as db:
                    db.execute("UPDATE op_catalog SET scope=?", ('{"road_names":"CONCURRENT"}',))
            return result

    with pytest.raises(ValueError, match="scope"):
        process_item(store, item, ConcurrentScope(), allow_apply=True)
    with sqlite3.connect(store.path) as db:
        assert json.loads(db.execute("SELECT fields FROM op_catalog").fetchone()[0]) == first.fields
