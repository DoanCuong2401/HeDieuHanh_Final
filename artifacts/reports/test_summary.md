# Final test summary

Scope: current uncommitted `completion/26134-final` implementation based on
`881ae44993d0f5fd5a705d017a9eb1d4f2799cf3`. These are observed local results,
not inferred from an earlier build or mock output.

| Final check | Observed result | Evidence |
| --- | --- | --- |
| `python3 -m pip check` in existing venv | Exit 0; no broken requirements | [Log](../logs/final/pip_check.log) |
| `python3 -m pytest tests/ -v` | Exit 0; **70 passed, 223 subtests passed**, 13 dependency deprecation warnings; 4.69 s | [Full log](../logs/final/python_tests.log) |
| Host C sanitizer/buffer harness | PASS, UBSan and warnings-as-errors | [C log](../logs/final/c_harnesses.log) |
| Host exporter/lifecycle/bounds harness | PASS, UBSan | [C log](../logs/final/c_harnesses.log) |
| Host accounting concurrency harness | PASS; 4 threads, 512 allocation/free pairs | [C log](../logs/final/c_harnesses.log) |
| Legacy fixtures disabled harness | PASS, mask 0 | [C log](../logs/final/c_harnesses.log) |
| Legacy fixtures mock-enabled harness | PASS, mask 31 only in isolated host test | [C log](../logs/final/c_harnesses.log) |
| Default demo incremental build | PASS with mask zero; normal/fuzz targets | [Build log](../logs/demo_fmzytg2f/build.log) |
| Normal three-hart QEMU | ls listing, `hello`, `fork test OK`, `ALL TESTS PASSED`; QEMU exit 0, no timeout/panic | [Console](../logs/demo_fmzytg2f/normal_console.log), [summary](demo_fmzytg2f/summary.json) |
| Separate measured workloads | Real selected-hook observations; cumulative **30 → 37 → 39**, zero drops | [CSV](../coverage/demo_fmzytg2f/measured_coverage.csv), [PNG](../coverage/demo_fmzytg2f/measured_coverage.png), [raw records](../coverage/demo_fmzytg2f/raw_observations/) |
| Normal disk preservation | SHA-256 unchanged during final snapshot demo | [Summary](demo_fmzytg2f/summary.json) |
| EDU001–EDU005 diagnostics/reduction | Exact expected diagnostics; each 7 → 1 steps; three original/reduced repetitions | [Fixture results](../fixtures/demo_fmzytg2f/), [records](../reproducers/educational/) |
| Saved-record shell replay | All five exit 0; two identical replay outputs per record; kernel reproduction false | [Replay logs](../replay/educational/), [verification](evidence_verification.json) |
| Recomputed measured coverage | Both historical/final runs matched raw KCOV-derived unions; no simulation substitution | [Verification](evidence_verification.json) |
| Evidence relocation | All 24 original files retained with unchanged SHA-256 values | [Manifest](artifact_migration.json) |
| Documentation links / artifact layout | PASS; 7 Markdown files checked; exactly the six requested artifact categories | Local final validation |
| Delivery hygiene / Git index | No artifact binaries or sensitive tracked filenames found; no staged files, commits, pushes or merges | [Inventory](file_inventory.json); filename check is not an exhaustive secret audit |
| `git diff --check` | PASS, no whitespace errors | Local final validation |

## Python coverage of behavior

Tests cover grammar seed/reset and validation, FD reuse/access modes and guest
encoding, deterministic reduction/validity/identity/error behavior, five safe
fixtures and their minimization records, diagnostic/identity tampering, replay
from another cwd and paths with spaces, process/timeout cleanup using mock QEMU,
result provenance, private filesystem behavior, malformed scenario encoding,
plot columns/numbers/order/provenance/PNG/Agg handling and demo phase separation.
Unit-test mock observations and synthetic CSVs are temporary validation data,
not empirical kernel results. Actual QEMU logs above are the guest evidence.

## Failures, warnings and tests not run

**No final failing tests.** Expected negative-case exceptions, malformed-record
rejection and deliberate host mock diagnostics are passing tests, not guest
vulnerabilities. Thirteen Matplotlib/Pyparsing deprecation warnings remain;
they do not fail the suite and were not suppressed by upgrading dependencies.

The final run did not execute the upstream crash-recovery suite, all slow guest
tests, upstream CI, guest fault injection or a live buggy-branch campaign.
`usertests -q` protection cases printed trap diagnostics and reported OK; these
trap PCs are not counted as coverage. Successful fixture replay is not actual
kernel-bug reproduction.

Environment versions and actual host-check exit codes:
[environment_and_host_checks.json](environment_and_host_checks.json).
Acceptance remains qualified by the [matrix](requirement_matrix.md) and
[known limitations](known_limitations.md), not 100% completion.
