"""Read-only public UI, bounded projection transport and finite scheduling checks."""

import base64
from datetime import UTC, date, datetime
from pathlib import Path

import httpx
import pytest
from streamlit.testing.v1 import AppTest

from saferev.operations.demo import run_demo
from saferev.operations.publication import (
    decode_snapshot,
    read_snapshot,
    read_supabase_snapshot,
    write_snapshot,
)
from saferev.operations.schedule import plan_slurm
from saferev.operations.store import OperationalStore

ROOT = Path(__file__).parents[1]


@pytest.fixture
def public_data(tmp_path):
    store = run_demo(tmp_path / "operations.sqlite")
    snapshot = store.snapshot(datetime.now(UTC))
    path = tmp_path / "public.json"
    write_snapshot(snapshot, path)
    return store, snapshot, path


def test_projection_roundtrip_is_sanitized_and_never_overwrites(public_data):
    store, snapshot, path = public_data
    assert read_snapshot(path) == snapshot
    fields = set(snapshot.records[0].model_dump())
    assert not fields & {"lease", "raw", "request", "model_configuration", "database"}
    before = store.path.read_bytes()
    with pytest.raises(FileExistsError):
        write_snapshot(snapshot, path)
    assert store.path.read_bytes() == before
    with pytest.raises(ValueError):
        decode_snapshot(b"{" + b" " * 2_000_000)
    with pytest.raises(ValueError):
        decode_snapshot(b'{"version":"operational-public-v1","version":"forged"}')


def test_public_supabase_reader_is_get_only_and_rejects_privileged_keys(public_data):
    _, snapshot, _ = public_data
    calls = []

    def handle(request):
        calls.append(request)
        assert request.method == "GET" and request.url.path == "/rest/v1/saferev_public"
        assert dict(request.url.params) == {"id": "eq.current", "select": "payload"}
        return httpx.Response(200, json=[{"payload": snapshot.model_dump(mode="json")}])

    with httpx.Client(transport=httpx.MockTransport(handle)) as client:
        actual = read_supabase_snapshot(
            "https://abcdefghijklmnopqrst.supabase.co", "sb_publishable_AUTHORED", client=client
        )
        assert actual == snapshot and len(calls) == 1
        encoded = base64.urlsafe_b64encode(b'{"role":"service_role"}').decode().rstrip("=")
        for key in ["sb_secret_private", f"head.{encoded}.signature", "not-a-public-key"]:
            with pytest.raises(ValueError):
                read_supabase_snapshot(
                    "https://abcdefghijklmnopqrst.supabase.co", key, client=client
                )
        assert len(calls) == 1
        with pytest.raises(ValueError):
            read_supabase_snapshot("https://example.org", "sb_publishable_x", client=client)


@pytest.mark.parametrize("status,body", [(500, {}), (200, []), (200, [{"payload": {}}])])
def test_public_remote_failure_never_fabricates_results(status, body):
    with (
        httpx.Client(
            transport=httpx.MockTransport(lambda _: httpx.Response(status, json=body))
        ) as client,
        pytest.raises((ValueError, httpx.HTTPError)),
    ):
        read_supabase_snapshot(
            "https://abcdefghijklmnopqrst.supabase.co", "sb_publishable_AUTHORED", client=client
        )


@pytest.mark.parametrize(
    "page",
    ["Overview", "Alert explorer", "Change details", "Methods & results", "Processing status"],
)
def test_public_pages_are_read_only_and_clearly_authored(public_data, monkeypatch, page):
    store, _, path = public_data
    before = store.path.read_bytes()
    monkeypatch.setenv("SAFEREV_PUBLIC_SNAPSHOT", str(path))
    monkeypatch.setenv("SAFEREV_PUBLIC_MODE", "preview")

    def forbidden(*args, **kwargs):
        raise AssertionError("Public UI must not open a ledger or create a network client")

    monkeypatch.setattr(OperationalStore, "__init__", forbidden)
    monkeypatch.setattr(httpx.Client, "__init__", forbidden)
    app = AppTest.from_file(str(ROOT / "legacy_public_app.py"), default_timeout=20).run()
    app.radio(key="public_page").set_value(page).run()
    assert not app.exception
    assert any("AUTHORED SOFTWARE PREVIEW" in item.value for item in app.warning)
    assert not any("Queue" in item.label or "Run" in item.label for item in app.button)
    assert store.path.read_bytes() == before
    if page == "Change details":
        assert len(app.dataframe) >= 2
        assert len(app.dataframe[1].value) == 2


def test_live_ui_refuses_authored_results(public_data, monkeypatch):
    _, _, path = public_data
    monkeypatch.setenv("SAFEREV_PUBLIC_SNAPSHOT", str(path))
    monkeypatch.setenv("SAFEREV_PUBLIC_MODE", "live")
    app = AppTest.from_file(str(ROOT / "legacy_public_app.py"), default_timeout=20).run()
    assert not app.exception
    assert any("could not be verified" in item.value for item in app.warning)
    assert not app.metric and not app.dataframe


def test_empty_public_app_does_not_open_store_or_generate_demo(tmp_path, monkeypatch):
    for key in (
        "SAFEREV_PUBLIC_SNAPSHOT",
        "SAFEREV_PUBLIC_SUPABASE_URL",
        "SAFEREV_PUBLIC_SUPABASE_KEY",
    ):
        monkeypatch.delenv(key, raising=False)
    monkeypatch.setenv("SAFEREV_RESEARCH_DIR", str(tmp_path))
    app = AppTest.from_file(str(ROOT / "legacy_public_app.py"), default_timeout=20).run()
    assert not app.exception
    assert any("No data has been published" in item.value for item in app.info)
    assert not list(tmp_path.iterdir())


def test_source_filter_controls_view_and_empty_selection(public_data, monkeypatch):
    _, _, path = public_data
    monkeypatch.setenv("SAFEREV_PUBLIC_SNAPSHOT", str(path))
    monkeypatch.setenv("SAFEREV_PUBLIC_MODE", "preview")
    app = AppTest.from_file(str(ROOT / "legacy_public_app.py"), default_timeout=20).run()
    app.multiselect(key="public_sources").set_value(["GTFS"]).run()
    assert app.metric[0].value == "2"
    app.multiselect(key="public_sources").set_value([]).run()
    assert app.metric[0].value == "0" and not app.exception


def test_finite_schedule_has_bounds_correct_timezone_and_no_authority():
    plan = plan_slurm(
        date(2026, 11, 29), days=7, account="APPROVED_ACCOUNT", partition="APPROVED_GPU"
    )
    assert not plan["submission_authorized"] and plan["max_model_calls"] == 840
    assert len(plan["windows"]) == 21
    assert plan["windows"][0]["begin_utc"] == "2026-11-29T12:00:00+00:00"
    assert plan["windows"][0]["deadline_utc"] == "2026-11-29T14:00:00+00:00"
    assert "--no-requeue" in plan["windows"][0]["sbatch_options"]
    assert "--dependency=singleton" in plan["windows"][0]["sbatch_options"]
    spring = plan_slurm(date(2027, 3, 13), days=2, account="a", partition="p")
    assert spring["windows"][0]["begin_utc"].endswith("12:00:00+00:00")
    assert spring["windows"][3]["begin_utc"].endswith("11:00:00+00:00")


@pytest.mark.parametrize(
    "days,account,partition", [(0, "a", "p"), (8, "a", "p"), (1, "--bad", "p"), (1, "a", "p;sh")]
)
def test_unsafe_schedule_parameters_fail(days, account, partition):
    with pytest.raises(ValueError):
        plan_slurm(date(2026, 11, 29), days=days, account=account, partition=partition)


def test_operator_publication_is_explicit_bounded_and_acknowledged(public_data):
    from saferev.operations.publisher import publish_supabase
    from saferev.research_contract import digest

    _, snapshot, _ = public_data
    calls = []
    revision = digest(snapshot.model_dump(mode="json"))

    def handle(request):
        import json

        calls.append(request)
        body = json.loads(request.content)
        assert request.method == "POST"
        assert request.url.path == "/rest/v1/rpc/saferev_publish_projection"
        assert body["p_expected_revision"] is None and body["p_revision"] == revision
        assert request.headers["apikey"] == "sb_secret_AUTHORED_TEST_ONLY"
        return httpx.Response(200, json={"revision": revision})

    with httpx.Client(transport=httpx.MockTransport(handle)) as client:
        with pytest.raises(PermissionError, match="Authored"):
            publish_supabase(
                snapshot,
                "https://abcdefghijklmnopqrst.supabase.co",
                "sb_secret_AUTHORED_TEST_ONLY",
                expected_revision=None,
                client=client,
            )
        assert not calls
        assert (
            publish_supabase(
                snapshot,
                "https://abcdefghijklmnopqrst.supabase.co",
                "sb_secret_AUTHORED_TEST_ONLY",
                expected_revision=None,
                allow_authored_preview=True,
                client=client,
            )
            == revision
        )
        with pytest.raises(PermissionError, match="operator"):
            publish_supabase(
                snapshot,
                "https://abcdefghijklmnopqrst.supabase.co",
                "sb_publishable_TEST",
                expected_revision=None,
                allow_authored_preview=True,
                client=client,
            )
        assert len(calls) == 1


@pytest.mark.parametrize("status,body", [(409, {}), (200, {"revision": "a" * 64})])
def test_failed_publication_is_not_retried_or_reported_success(public_data, status, body):
    from saferev.operations.publisher import publish_supabase

    _, snapshot, _ = public_data
    calls = []

    def handle(request):
        calls.append(request)
        return httpx.Response(status, json=body)

    with (
        httpx.Client(transport=httpx.MockTransport(handle)) as client,
        pytest.raises((httpx.HTTPError, ValueError)),
    ):
        publish_supabase(
            snapshot,
            "https://abcdefghijklmnopqrst.supabase.co",
            "sb_secret_TEST",
            expected_revision="b" * 64,
            allow_authored_preview=True,
            client=client,
        )
    assert len(calls) == 1


def test_unqualified_operational_analysis_cannot_reach_public_host(public_data):
    from saferev.operations.contracts import PublicSnapshot
    from saferev.operations.publisher import publish_supabase

    _, snapshot, _ = public_data
    value = snapshot.model_dump(mode="json")
    for record in value["records"]:
        record["material"] = "OPERATIONAL_CAPTURE"
    operational = PublicSnapshot.model_validate(value)
    with pytest.raises(PermissionError, match="qualified"):
        publish_supabase(
            operational,
            "https://abcdefghijklmnopqrst.supabase.co",
            "sb_secret_TEST",
            expected_revision=None,
        )


def test_public_export_excludes_stores_evidence_and_credentials_and_refuses_overwrite(tmp_path):
    import hashlib

    from saferev.operations.export import export_public

    destination = tmp_path / "runtime"
    manifest = export_public(destination)
    assert manifest and all(
        hashlib.sha256((destination / name).read_bytes()).hexdigest() == sha
        for name, sha in manifest.items()
    )
    assert (destination / "app.py").read_bytes() == (ROOT / "legacy_public_app.py").read_bytes()
    assert not any(name.startswith(("data/", "outputs/", ".git/")) for name in manifest)
    assert not any(
        "store.py" in name
        or "publisher.py" in name
        or "worker.py" in name
        or "secrets" in name
        or name.endswith(".sqlite")
        for name in manifest
    )
    with pytest.raises(FileExistsError):
        export_public(destination)
