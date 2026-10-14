# Shared-parent semantic access guard

A development record ID cannot authorize an aggregate source file that also contains
reserved, quarantined or otherwise protected records. The guard checks canonical
parent paths (including field-pointer requests) and protected raw hashes to reject
copies. The denial is appended before raising; source content is never delivered.
Structural metadata access and original v1 assignment remain unchanged.

Two focused regressions and the actual shared-parent denial pass. Full suite 603,
Ruff/strict Mypy and the original pilot pass. Parent/new module hashes and the exact
access-only patch preserve the pre-delivery amendment. No runtime model or source
semantic inspection occurred. This local guard is not OS isolation or a complete
source-only packet/role-delivery mechanism; that remains gated by the future freeze.
