"""Offline deterministic interleaving of a second registry writer; synthetic inputs only."""

import json
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path("tests").resolve()))
import test_membership as fixtures
from test_fresh_intake import wzdx

import saferev.membership as membership
from saferev.group_registry import VersionRecord
from saferev.metadata_index import load_registered_index

with tempfile.TemporaryDirectory(prefix="saferev-review-race-") as temporary:
    folder = Path(temporary)
    with patch.object(fixtures, "road_fixture", lambda: json.loads(wzdx())):
        f = fixtures.setup(folder)
    registry = f[2]
    original_screen = membership.screen_registered_intake
    injected = []

    def interleaved_screen(old, incoming, *, registry):
        links = original_screen(old, incoming, registry=registry)
        target = next(n for n in incoming if n.version.source_policy_ready)
        value = target.version.model_dump()
        value.update(
            record_id="concurrent-exposed-copy",
            raw_path=str(folder / "exposed-copy.json"),
            origin="EXPOSED_LEGACY",
            exposure="SEMANTIC",
        )
        late = VersionRecord.model_validate(value)
        registry.ingest([late], [], actor="second-writer", role="fixture", session="interleaved")
        injected.append((target.version.record_id, late.record_id))
        return links

    with patch.object(membership, "screen_registered_intake", interleaved_screen):
        result = fixtures.run(f, folder / "run")
    target_id, late_id = injected[0]
    components = registry.components()
    target = next(c for c in components if target_id in c.record_ids)
    late = next(c for c in components if late_id in c.record_ids)
    assert target is not late and target.assignment_keys
    index_pin = result["next_metadata_index"]
    try:
        load_registered_index(
            Path(index_pin["path"]),
            expected_sha256=index_pin["sha256"],
            registry=registry,
            actor="test",
            session="verify",
        )
    except ValueError as error:
        index_error = str(error)
    else:
        raise AssertionError("Expected incomplete emitted index")
    print(
        json.dumps(
            {
                "transaction_status": result["status"],
                "new_assignment_keys": result["new_assignment_keys"],
                "fresh_component_status": target.status,
                "concurrent_exposed_component_status": late.status,
                "exposed_copy_joined": late_id in target.record_ids,
                "next_index_error": index_error,
            },
            indent=2,
        )
    )
