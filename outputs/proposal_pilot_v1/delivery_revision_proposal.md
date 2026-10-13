# Proposed delivery revision — not authorized or frozen

The v1 prompt, packet, schema, protocol and 16 bound modules remain unchanged.
No proposer has been invoked. This document proposes a delivery choice only.

Preferred resolution: a documented host feature that accepts the exact verified
runtime string as `collaboration.spawn_agent.message`, preserving all v1 rules.

If that feature is unavailable, the proposed alternative requires explicit user
approval and a separately preserved v2 procedure before inference:

- Keep Astra medium and `fork_turns="none"`; retain source packet/schema contents,
  target questions, raw-first output handling and frozen retry policy.
- Render a dedicated source-only task file and bind its bytes/hash in the new
  procedure. Permit a fresh proposer one read of that file with hash verification;
  prohibit all other files, browsing, agents and tools after the read.
- Record bootstrap instructions, the exact read call/output, hashes and all visible
  tool activity. Tool availability remains procedural, not an enforced sandbox.
- Document that bootstrap/file delivery differs from v1's single inline message and
  no-tools instruction. Review and freeze the new prompt/procedure before inference;
  do not represent it as an unchanged v1 attempt or silently repair the old freeze.

Approval would authorize preparing/reviewing this delivery revision within 1.3,
not semantic review, real execution, a different provider or later project stages.
