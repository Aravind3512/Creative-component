# Superseded collector build candidate

This package passed its recorded offline installation and authored collector/UI smoke.
Final review then found a caller-owned mutable-batch transfer gap, recorded in
../operational_collection_v1/snapshot_guard_before.txt. The source guard was corrected
after this build. Retain these exact artifacts as pre-fix evidence; use the corrected
local_release_v4 package instead. No real source/model/cloud/Nova action occurred.
