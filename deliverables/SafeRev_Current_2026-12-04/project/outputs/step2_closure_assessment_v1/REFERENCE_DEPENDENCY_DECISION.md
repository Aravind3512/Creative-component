# Specific prerequisite decision before reserved reference production

This is a proposed scope decision, not execution authority. The existing frozen
protocol (sections 1, 3, 4 and 7) requires method/input-transform freeze and a resolved
run manifest before reserved semantic/reference inspection. Decisions.md explicitly
retains that dependency even when it extends beyond Step 2. Current instructions
exclude starting Steps 3–4 and selecting the final application runtime.

A narrow extension could authorize **offline implementation and review of only the
method/input-transform prerequisites needed for that freeze**, while keeping reserved
material sealed, leaving runtime/provider selection unresolved, making no model or
real claim calls, and preserving the original protocol. Candidate work would require
its own concrete implementation plan tied to section 7: source-aware scoped input/
prior-state mapping, exact method adapter interfaces, validation/replay gates and
a frozen input/output transform inventory. A paper-only hash of unimplemented
methods is insufficient. Such an extension would remove only the scope restriction;
runtime/role availability, source coverage and every other gate would still apply.

Alternatively retain the present Step 2-only scope and record 2.6 as blocked on that
dependency. Do not silently revise the frozen protocol, select a provider, equate
chat-agent access with production availability, or label incomplete Step 2 closed.
