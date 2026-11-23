# Operational source-order regression

Reproduced an unsafe sequence in the new local reference queue: establish 14:00
state, receive/defer a late 13:20 version, then receive a 13:40 version. Comparing with
last arrival admitted 13:40 despite the already newer retained state. Original failing
regression is preserved. Intermediate julianday sorting passed minute-scale ordering
but failed the 100-microsecond case; that failure is also retained.

Final fix sorts normalized fixed-width UTC timestamps with exact Python datetime
microsecond precision, using arrival order only for equal clocks. A deterministic
SQLite function is registered per connection; no schema/data migration or historical
artifact rewrite. Both cases now defer and preserve newer state. SQL hosted adapters
must keep exact timezone-aware ordering rather than porting the approximate expression.

27 focused tests passed in 0.75s; full 1,359 passed, one skipped, 21 subtests in
49.46s; Mypy 127 files and changed Ruff pass. No source/model/reserved access or
registry writes. Raw regression outputs and source hashes remain retained here.
