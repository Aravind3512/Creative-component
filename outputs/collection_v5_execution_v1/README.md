# Approved v5 capture verification — prepared before the windows

Three byte auditors are ready in cycle_01..03/verify_capture.py. No capture has
started. Original approved cards/proposal windows/resource caps remain unchanged.
preparation.json binds each auditor/card/store/window and the exact verified v4
parent. Only OUT,STORE,CARD,CARD_SHA,SESSION constants differ; comparison verifies
all remaining receipt/decoder/EOF/bound/window/hash/CAS/preservation logic unchanged.

Preparation checks:44focusedtests5.06s/full696includingcountregressions39.79s,
Ruffno-cache,strictMypy54projectfiles+3auditors,frozenpilot and exactin-memory saved
packet/replay/legacyCAP reproduction PASS. Original combinedMypy duplicate-basename
mapping diagnostic is retained; --explicit-package-bases correctly maps allthree
namespace modules without suppression or sourcechanges. No UI/source/protocol change.

## Actual execution prerequisites — still required at each window

1. Read latest human instructions, canonicalstate, actualusage/code/card/materialpins,
   currentwindow, locks/concurrentwork and absent single-use rawstore. Approval is
   already recorded for allthreecycles; do not ask again or shift windows.
2. Only INSIDE the matching approvedwindow, create a fresh protected_before.json
   mapping current git-ls-files to SHA256 in that cycle's directory. Record actual
   passing preflight.json with current time/usage/pins/storeabsence. Neither file
   is created by this preparation; never reuse an old baseline/preflight.
3. Invoke capture_guardv2 once with the approvedcard/exactSHA and declaredrawstore,
   preserving stdout/stderr in the cycle's new capture.log. No retries or extending
   the window, even on partial/failure. Data directory existence consumes the run.
4. Preserve worker results/partials, then run that cycle's verify_capture.py ONCE
   into a new audit.log. It records structuralACCESS before byte/receipt inspection.
   Retain audit_failure/binding_failure outputs; never overwrite or replay a failure.
5. Snapshot exact registry bytes after ACCESS even on failure, preserve all existing
   snapshot archives, independently verify archive/raw hashes, update canonical
   state/worklog and checkpoint the actual outcome. No pair/readiness credit from
   raw capture, HTTP200, byte fidelity or passing tests alone.
6. After that sourcewindow CLOSES, prepare a separate membershipcard from the
   THEN-CURRENT full metadataindex/dependencies and exact newreceipt/database hashes.
   Preserve original transactionresult, snapshot and separate post-audit. Reuse the
   corrected v2 pinned-prior-count check, never the old literal19768auditor. Do not
   parse fresh source fields or advance references before grouping/reservation gates.

Approved paths, windows, resource bounds, hashes and rawstores are authoritative in
outputs/collection_approved_v5/README.md and approval_receipt.json. Use the existing
scheduled continuation; no activewaiting, newrunner/service/chat/schedule change.
Currentindex23,550 and WZDx3pairs/2dev/1reserved/0seq are unchanged. Mirror/context/
exposure/clock/reference/source-accuracy limits remain; Step2.5 stays incomplete.
