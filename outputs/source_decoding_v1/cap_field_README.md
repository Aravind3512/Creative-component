# CAP field validation checkpoint — October 13, 2026

Added cap_validation.py beside the preserved structural/carrier decoders. It checks
ordered CAP element/cardinality boundaries, enum/scalar/container structure,
distribution conditions, identifier restrictions, finite WGS84 polygon/circle and
altitude constraints, independent information clocks and selected declared IPAWS
requirements. Original decoded nodes and lexical fields survive all issues.

Authority: [OASIS CAP 1.2 sections 3.2–3.4](https://docs.oasis-open.org/emergency/cap/v1.2/CAP-v1.2-os.html)
and [OASIS IPAWS v1.0 Tables 1–2](https://docs.oasis-open.org/emergency/cap/v1.2/ipaws-profile/v1.0/cap-v1.2-ipaws-profile-v1.0.pdf).
The code does not certify full XSD/profile conformance or authenticate signatures.
Unknown extensions/conditional dissemination/related-message completeness remain
explicit. Public test codes and same-language overlap block ordinary claims; header
Cancel remains lifecycle-only. No field check licenses a claim mutation.

All 113 exposed legacy XML records were inspected. There are 65 unsupported foreign
namespace/element issues (one per IPAWS record); these are retained, not stripped to
make the schema pass. Legacy capture metadata remains unknown; zero eligible pairs
or fresh reserved groups result. cap_field_report.json records actual field outcomes.

24 focused CAP tests pass; 15 offline static acquisition tests pass. Full no-cache
combined suite: 425 passed in 9.20s. Ruff no-cache and strict Mypy (35 files including
both standalone audit/finite acquisition runner) pass. Existing AppTest coverage is
included; no UI change/server retry. Original freeze/saved packet/replay/CAP report
checks pass; cap_field_preservation.json retains baseline hashes. Early lint/type
issues were corrected before final verification. The first evidence-builder read a
count as a row list and failed before writing; corrected to the saved report's rows.

Step 2.3 remains IN PROGRESS. Remaining CAP work includes explicit conditional
profile context, formal/schema unsupported-signature handling and parent-reference
integration; GTFS/WZDx policy integration is next. No live source/model claim work.
