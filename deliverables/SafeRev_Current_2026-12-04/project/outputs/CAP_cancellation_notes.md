# Saved CAP cancellation support

October 3, 2026. This is the first local feature after the Week 6 update. It does not change
the submitted Week 6 report or claim a reviewed benchmark.

CAP 1.2 makes the `info` block optional and permits a header-only cancellation. The previous
parser rejected all ten such files in the saved corpus. The parser now accepts only header-only
`Cancel` records, preserves the source identity and references, and marks `info_present=false`.
It still rejects header-only `Alert` and `Update` records. The application displays the missing
body clearly and disables single-alert LLM analysis for these cancellations.

The annotation draft now includes a `CANCELS` relation and can cite an exact declared CAP
reference when a cancellation has no headline or description. This records a reviewer's label;
it does not mutate claims or prove the cancellation's semantics.

`python -m saferev.corpus_audit` reads saved XML without changing it and exports an audit plus
normalized snapshots. The current run parsed 113/113 XML files, found ten header-only
cancellations, and resolved seven of their references. Three cancellation references remain
unmatched in the saved corpus. Overall there are 15 candidate reference links and 37 reference
issues. A resolved reference is only a candidate for manual chain verification.

The main difficulty was separating a valid header-only cancellation from an alert with missing
details. The new path accepts `Cancel` only, keeps body fields empty, and blocks LLM analysis so
metadata cannot be mistaken for an alert description. Tests cover parsing, link resolution,
annotation evidence, the offline audit, and the disabled analysis button.

Next: inspect candidate chains and the three unmatched cancellation references, then select
complete real chains for independent human review. Do not infer five verified chains from the
15 candidate links.
