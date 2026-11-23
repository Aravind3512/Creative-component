# Four-source collector preparation — November 23, 2026

Implemented pure admitted-byte preparation, NWS advertised-body context checks,
IPAWS carrier/derived-UTF-8 provenance, complete GTFS/WZDx snapshot binding, private
externally pinned bundles and staged private transfer with fsynced progress journals.
No source fetch, registry access, actual model call, cloud migration/deployment,
SSH/Nova/Slurm or scheduler action occurred. Source/research/admission gates remain.

New code: operations/collection.py, collection_demo.py; additive handoff API and
collection-demo command. Existing source parsers and frozen evidence are unchanged.
Prepared source projection is not authentication, benchmark eligibility, model
qualification or execution permission. Private bundles/journals never enter the
public runtime. The public schema/UI and public_runtime_v2 export are unchanged.

## Reproduce locally

Run from the repository root with a NEW output directory:

    .venv/bin/python -m saferev.operations collection-demo --output /private/tmp/saferev-collection-new

Review report.json and public.json; individual manifests retain carrier hashes,
selectors, derived/supplied raw references, clocks, omissions and failure/context
statuses. The retained authored_demo/ is one actual CLI run: eight bundles/two versions
per family, local authored annotation/separate verification controls, guarded catalog
and sanitized public output. All bytes there are authored software fixtures, not
captured alerts or reference/accuracy evidence. No automatic overwrite occurs.

## Final verification

- focused_final_snapshot.txt:159passed10.86s across source preparation, transfer,
  private PostgreSQL integration, local controls and public boundaries.
- full_pytest_final.txt:1491passed,1skipped,21subtests58.42s. Environment:
  SAFEREV_PGLITE_PREFIX=/private/tmp/saferev-public-sql-20261122,
  PYTHONDONTWRITEBYTECODE=1; `.venv/bin/pytest -q -p no:cacheprovider`.
- mypy_final_snapshot.txt: strict133source files pass.
- ruff_final_snapshot.txt: changed Python passes. ruff_full_final.json: unchanged
 298pre-existing findings in the same five historical output builders.
- Maintained diff checks pass. Original raw pytest failure-log whitespace is retained.
- Corrected installable package: ../local_release_v4/.164runtime/guide inputs and
 154package resources match exact wheel bytes. Offline regular install, installed
 origins, eight external-pin bundle roundtrips and public collection-preview/history
 AppTests pass with actual HTTP construction forbidden. Existing .venv unchanged.

Actual SQL/shared Python integration uses disposable PGlite0.5.17 with mocked Storage/
REST, all four families/two versions and both selected-source/prepared-batch modes.
No actual gateway, Psycopg wire/TLS, managed permissions, simultaneous-session or clean
Linux/dependency-install proof is claimed. Original public/research/runtime gates stay.

## Retained failures and resolutions

Initial malformed CAP exceptions escaped row isolation; catch the existing typed
CapIngestError locally without altering the parser. The reused general JSON helper
accepted NaN; new preparation uses the retained CAP-carrier duplicate/nonfinite guards,
leaving frozen JSON code unchanged. Tests preserve rejection/continuation, encoding
conflicts, wrong/stale NWS identity, duplicate IDs beyond the prefix, original GTFS
entity selectors, differential/empty feeds, byte/row bounds and tampered bundles.

Final snapshot_guard_before.txt demonstrates caller-owned batch mutation during
Storage I/O reaching an enqueue. Fixed by returning/using the independently rebuilt
snapshot for writing/transfer. Final regression passes. local_release_v3 remains the
superseded pre-fix install-smoke candidate; local_release_v4 contains the correction.
The earlier full1490test result is preserved as full_pytest_before_snapshot.txt.

Next: finite collector/controller and concrete campaign preparation. Actual new
four-root acquisition must use capture_guard v2 and separately approved exact
endpoints/windows/aggregate bounds. Cloud resources/activation and qualified actual
inference remain open; Nova work remains excluded.
