# Required NWS context evidence — non-executable next-gate specification

This document defines a bounded acceptance proposal. It is not a source assertion,
new capture approval, profile change or authority to resolve registry context.
Every proof pack must retain the source bytes and their path/hash, acquisition
receipt, time bounds, original issuer/version binding, uncertainty and failures.

| Gate | Evidence that must be established | Evidence that does not suffice |
| --- | --- | --- |
| Dissemination/use context | A source-bound assertion about the applicable channel/use context, with documented applicability to the exact message/version or defensible bounded issuer/use scope; provenance for any channel, must-carry or originator assertion | `IPAWSv1.0` declaration, NWS carrier identity, HTTP 200/content-type, EAS-related parameter presence alone, or a caller selecting an arbitrary default channel |
| Related-unexpired completeness | A defined related-message universe and reference time; a bounded acquisition/retention argument for why that universe is covered; identity, chronology and expiry checks; all required bodies or explicit missing cases | A complete registry index, an isolated list of references, an active-feed snapshot, one top-100 archive page, or completing the first 64 sorted URLs |
| Application of proof | A reviewed non-promoting validator first; provenance/hash checks; explicit residual gaps and hard failures; then a separately verified context transition and additive complete index if authorized | Changing a frozen card, rerunning the consumed v5 import, clearing a reason string, treating a model judgment as source context, or forcing an unready node into a quota |

Before proposing any network request, identify the exact asserted fact that its
response can support. Bind the endpoint to a named public source and define the
minimum request/window/byte/time bounds. If the proposed response cannot establish
the required fact, retain the blocker instead of requesting it merely to increase
record counts. Public documentation may explain a general rule without proving
per-message delivery or complete incident history.

Do not request all 397 omitted URLs automatically. A metadata-only identity/expiry
inventory would first need to identify relevant source-declared candidates and
retain ambiguity. Even a complete advertised list need not be the complete related
source universe. Existing acquisition approvals are consumed/closed; none is renewed
by this plan.

The unsupported ordinary-public/non-Actual-public source version remains excluded.
Dissemination or completeness context cannot erase its protected hard failures.

Next permitted independent research unit: rebind the existing WZDx inventory to the
current complete index and exposure/groups while NWS context evidence is blocked.
That is a coverage audit, not authority for additional collection or new quota credit.
