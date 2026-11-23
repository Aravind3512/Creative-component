# Private raw-vault boundary: offline verification

Operator-only adapter; no cloud project was connected and no bytes were transferred.
Source pins: source_manifest.json. Results: verification.json and retained logs.

- GET exact hash/length before upload, POST create-only if missing, then GET/read-verify.
- Existing corrupt data is never overwritten. Conflicting creation requires identical
  readback. Lost acknowledgment never triggers a second upload. No redirects, public
  URLs or bucket provisioning. Declared size bounds compressed readback as well.
- Fixed private bucket; strict content-hash paths, 20 MB per-object ceiling; public
  keys/incorrect hosts/forged unchecked references refused before network access.
- Shared operator credentials are excluded from the public runtime; publisher tests
  still pass. No collector, model gateway or automatic transfer is enabled.

65 focused tests pass in 7.32s; full 1,357 pass / one skip / 21 subtests in 52.55s;
strict Mypy 127 files and changed Ruff/diff pass. Whole Ruff baseline remains 298
findings in five unchanged historical builders. Initial Mypy error is preserved:
the literal bucket default needed Final typing, now fixed. No product test failure.

check_vault_sql.mjs uses the same disposable PGlite 0.5.17 runtime as the previous
public projection check. Seventeen checks pass on representative Storage tables,
covering restrictive denial alongside permissive policies, service-role access,
unchanged other buckets, safe reapplication, incompatible configuration refusal and
rollback when Storage RLS is disabled. These are not actual Supabase gateway or
provider-managed schema tests. Run the migration only after reviewing the real project.

Protocol references: [standard uploads](https://supabase.com/docs/guides/storage/uploads/standard-uploads),
[Storage access control](https://supabase.com/docs/guides/storage/security/access-control),
[official SDK paths](https://github.com/supabase/storage-py/blob/main/storage3/_sync/file_api.py).

The hosted queue must bind selected source bytes and finite approved transfer limits
before ingest. A saved object/receipt grants no source or research admission. No new
requests, inference, reserved access or registry writes occurred in these checks.
