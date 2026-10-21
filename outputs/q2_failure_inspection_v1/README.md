# Actual Q2 failure inspection — October21

The existing Pipeline now displays frozen actual Q2 failure metadata on demand.
It reports the180second annotation timeout,0raw bytes, no verification/control call,
external backend abort and13qualification/0study reservations. It adds no inference,
source renewal, queue, retry or application authority. Original model/study gates
remain unmet; software evidence does not establish semantic correctness.

- `actual_ui.json`: final actual AppTest inspection, timings, implementation pins,
  unchanged ledger/registry hashes and displayed metadata.
- `focused.txt`:19passed, including tampering, no-write and existing worker UI smoke.
- `pytest.txt`:1141passed/36.42seconds.
- `ruff.txt`, `mypy.txt`: no-cache checks passed, strict typing103source files.
- `actual_ui_before_ownership_guard.json`, `pytest_before_ownership_guard.txt`:
  preceding checks retained before experiment-ownership hardening; final evidence
  is above. They are not separate model experiments.

Reproduce via docs/maintenance/LOCAL_INSPECTION_REPRODUCTION.md. No model server is
needed. This reader validates historical bindings only; it deliberately does not
renew current source eligibility or authenticate arbitrary live catalogs. Frozen
Q2 evidence is unchanged. Never rerun its stopped drivers to populate this panel.
