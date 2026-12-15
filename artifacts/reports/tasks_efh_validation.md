# Tasks E, F, H validation

## E: repeatable demo

Run `python3 scripts/demo_reliability.py --run` from the project environment.
The demo now streams actual console chunks immediately, reports observed started
and completed guest test counts, configured normal/measured deadlines, actual
selected-hook metrics, fixture diagnostics and the final result. Snapshot mode,
private temporary images, terminate/kill/reap handling and disk-hash preservation
remain in use. Fixture results never contribute to measured coverage.

Fresh actual run: [summary](demo_a_wjqd70/summary.json),
[console/workflow](../logs/tasks_efh/demo.log). Normal tests passed, five host
fixtures passed, selected-hook cumulative counts were 30, 37, 39 and the disk
was unchanged. It used prepared binaries, not a new guest build. Streaming output
callbacks are inside the runner cleanup exception boundary. Console accumulation
still lacks a byte cap, and no global campaign deadline is claimed.

## F: recorded-data PNG and CSV

The plotter adds final unique-entry count and execution mode to the image, plus
the recorded seed when supplied. Missing seeds are explicitly N/A, never guessed.
Campaign CSVs now record their actual seed; inconsistent/noninteger seeds are
rejected. `--csv-output` exports the validated source CSV unchanged, refusing to
overwrite input/PNG. Existing provenance, monotonicity, numeric and Agg checks
remain active. Workload-index plots are fixed workload observations, not fabricated
fuzz iterations or full-kernel coverage.

Replotted [measured PNG](../coverage/tasks_efh/measured.png) and exported
[CSV](../coverage/tasks_efh/measured.csv) directly from the fresh execution:
final unique selected-hook transitions = 39, mode=qemu, seed=N/A. Raw records
remain under the actual demo run's coverage/log directories.

## H: formatter and CI

The original local `make fmt` FAILED: clang-format 14 rejects the newer
`ReflowComments: Never` enum, and uses `AlwaysBreakAfterReturnType` instead of
`BreakAfterReturnType`. The source configuration retains `ReflowComments: Never`.
The new formatter wrapper translates only those equivalent configuration keys
for the older formatter; other errors propagate normally. No formatting check
is skipped. CI installs clang-format-14 explicitly, matching the local default;
`CLANG_FORMAT` can select another executable for explicit compatibility testing.

Formatting normalized three headers and the ecall layout in user/fuzzexec.c.
A second full formatting pass succeeded with identical C/H hashes (idempotent),
including kernel/proc.h and user/fuzzexec.c. The upstream CI command remains
`make fmt && git diff --exit-code`; build, usertests and crash checks are retained.

**The complete working-tree Git diff check still exits 1 because intentional
uncommitted implementation/formatting edits exist.** Nothing was staged, reverted,
committed or hidden to force a green result. CI must run on a reviewed commit
containing those formatted files. Remote CI and Ubuntu package availability were
not executed here, so a remote green run is NOT VERIFIED. See
[formatter log](../logs/tasks_efh/fmt_final.log) and preserved initial failure logs.

The Python suite and real demo passed; exact latest test totals are in
[final test log](../logs/tasks_efh/pytest_final.log). Dependency deprecation warnings
remain. `git diff --check` is clean. No coverage data was invented, guest faults
enabled, CI checks disabled, or commits/pushes made.
