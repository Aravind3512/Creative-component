"""The saved-corpus audit reports candidates without inventing chain verification."""

from pathlib import Path

from saferev.corpus_audit import audit_saved_cap

FIXTURE = Path("data/fixtures/sample_cap.xml")


def test_audit_counts_header_only_cancel_and_keeps_failures_visible(tmp_path: Path) -> None:
    (tmp_path / "prior.xml").write_bytes(FIXTURE.read_bytes())
    (tmp_path / "cancel.xml").write_text(
        '<alert xmlns="urn:oasis:names:tc:emergency:cap:1.2">'
        '<identifier>cancel-001</identifier><sender>demo@weather.gov</sender>'
        '<sent>2026-09-20T13:00:00-05:00</sent><status>Actual</status>'
        '<msgType>Cancel</msgType><scope>Public</scope>'
        '<references>demo@weather.gov,NWS-DEMO-002,2026-09-20T12:00:00-05:00</references>'
        '</alert>',
        encoding="utf-8",
    )
    (tmp_path / "invalid.xml").write_text("<invalid", encoding="utf-8")

    audit, snapshots = audit_saved_cap(tmp_path)

    assert audit["xml_files"] == 3
    assert audit["parsed"] == 2
    assert audit["header_only_cancellation_count"] == 1
    assert audit["candidate_reference_link_count"] == 1
    failures = audit["failed_records"]
    assert isinstance(failures, list) and len(failures) == 1
    assert failures[0]["file"] == str(tmp_path / "invalid.xml")
    assert "invalid CAP XML" in failures[0]["reason"]
    assert len(snapshots) == 2
    assert any(message.message_type == "Cancel" for message in snapshots)


def test_ipaws_name_is_marked_archived_by_local_corpus_convention(tmp_path: Path) -> None:
    (tmp_path / "ipaws-sample.xml").write_bytes(FIXTURE.read_bytes())

    audit, snapshots = audit_saved_cap(tmp_path)

    assert audit["source_counts"] == {"IPAWS": 1}
    assert len(snapshots) == 1
    assert snapshots[0].archived is True
