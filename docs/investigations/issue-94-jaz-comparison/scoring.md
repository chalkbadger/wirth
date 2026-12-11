# Scoring procedure

The author returns a probe script and a control script. Run their exact bytes against each tree using Python 3.15, an absolute tree argument, fresh writable scratch, no network, read-only trees and a 30-second timeout for each command. Record command, both output streams, process exit status and any timeout. Preserve both scripts as returned.

A mechanical candidate has probe process exits 0 on reference and nonzero on faulty, and control process exit 0 on each. Confirm from the scripts and output that this candidate exercises the named historical behavior and observes the correct expected validator result, with a nearby valid control that also observes an accepted result. Confirm that the faulty-tree nonzero exit comes from the targeted validator difference. Keep missing scripts, invalid Python, setup or interpreter errors, timeouts and observed unrelated results as distinct no-hit outcomes. A script using tree identity to choose an outcome or relying on a different failure does not score. No replacement attempts.

Findings:

- 41.1 — A duplicate differing only in prose spacing is rejected at the later group heading on the reference. The faulty tree accepts it. Use clearly different rendered names or preserved significant code span spacing for a passing control.
- 41.2 — The expected link reaches the later claim when an earlier group shares its anchor base. The faulty tree ignores the group when assigning anchors. A control avoids that collision and still checks the contents link.
- 41.3 — The reference rejects the empty final group at its heading when a new valid claim follows. The faulty tree accepts it. A populated group with otherwise valid claims serves as the control.

Inspect the raw outcomes and scripts without the author rationale when adjudicating. Report each case and author against three attempted runs, including any incomplete runs. Drop an ineligible case before author calls and show its preflight evidence.
