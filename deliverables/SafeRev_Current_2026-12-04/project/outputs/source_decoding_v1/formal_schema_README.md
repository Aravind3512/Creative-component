# Offline formal source schemas — October 13, 2026

source_schema.py validates CAP against the original OASIS 1.2 XSD and WZDx against
USDOT's v4.0 release schema with its official GeoJSON dependencies. Original bytes,
URLs/status/UTC/hashes and failed dependency-scope attempts remain in source receipts.
The original USDOT schema uses main-branch URI IDs; the pinned registry deliberately
maps those unchanged IDs to captured v4.0-tag bytes, not current main downloads.

Runtime assets are packaged under src/saferev/specs/ with a pinned manifest. These
copies are necessary for offline installed operation; provenance copies stay in
schema_source_receipts/. No schema bytes are rewritten. Every call rechecks hashes
before using compiled caches. CAP default insertion and remote location hints are
disabled, DTD/entities rejected, and unbundled JSON references have no network fallback.
Error inventories are bounded with completeness explicit. Syntax validity does not
establish signature authentication, semantic truth, source context or benchmark eligibility.
CAP's XSD deliberately admits a lax XML-signature namespace wildcard; this supersedes
the subset check's 65 unsupported-namespace diagnostics without authenticating signatures.

New local dependencies: xmlschema 4.3.2/elementpath 5.1.4; existing jsonschema 4.26.0
gets declared non-GPL format helpers; types-jsonschema provides strict development
coverage. pyproject declares dependencies and package assets while preserving prior
settings. No application runtime/model provider selection. Source versions in receipts.

8 focused tests, full 474 in 12.33s, Ruff and strict Mypy (38 files) pass. Pip reports
no broken requirements. All 113 original CAP XML and 13 WZDx snapshots validate syntax;
all remain exposed development evidence with unknown capture context, zero fresh
reserved/eligible pairs. Saved packet/replay and original freezes match. Original
protocol/card/worker/source/requirements/report bytes remain unchanged. No live realtime
or model calls. Step 2.3 remains open for final source/provenance/profile integration.
