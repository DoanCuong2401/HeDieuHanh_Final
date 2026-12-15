# Final requirement and acceptance matrix

Branch: `completion/26134-final`; base HEAD: `881ae44993d0f5fd5a705d017a9eb1d4f2799cf3`.
Implementation changes remain uncommitted. Requirement IDs follow the labels
provided in the conversation; the original assignment handout was not available.
PASS means demonstrated within the explicitly stated scope, not universal
correctness. PARTIAL means a useful implementation exists but the broader
original/end-to-end objective is not established. NOT VERIFIED subclaims are
listed separately. No 100% completion claim or fabricated coverage percentage.

## Mandatory: R01–R06, R09–R11

| ID | Requirement | Final status | Implementation and actual evidence | Missing functionality / limitations |
| --- | --- | --- | --- | --- |
| R01 | Grammar generator | **PASS** | [Grammar](../../fuzzer/grammar.py), [tests](../../tests/test_grammar.py): reproducible seeds/reset, eight syscalls, bounded counts, FD lifecycle/access modes, strict validation, canonical serialization; generated workloads encode for the guest | FD model assumes open/pipe succeed, parent-only fork; not runtime reconciliation of actual resource outcomes |
| R02 | Coverage buffer | **PASS — selected scope** | [Buffer](../../kernel_patches/kcov_san.c), [exporter](../../kernel_patches/fuzz_cov.c), [isolated tests](../../tests/test_fuzz_cov.c); real KCOV runs and [measured CSV](../coverage/demo_fmzytg2f/measured_coverage.csv) | 256-PC prefix per operation; tracing only sysproc/sysfile compiler sites; no full-kernel CFG or percentage; supported export uses one tracked worker/hart |
| R03 | Page poisoning | **PASS — reuse integrity scope** | [Allocator hooks](../../kernel/kalloc.c), [C tests](../../tests/test_kcov_san.c), normal xv6 regression with hooks linked | Check on reuse excludes metadata prefix; cannot detect all UAF, same-value writes, general live-object overflow or duplicate free |
| R04 | Runner/framework integration | **PASS — standalone framework** | [QEMU runner](../../fuzzer/qemu_runner.py), [adapter](../../fuzzer/xv6_runner.py), [guest executor](../../user/fuzzexec.c), CLI backend, unit tests and actual [demo summary](demo_fmzytg2f/summary.json) | Existing upstream CI/new-framework integration and full crash suite not verified; guest blocking is not automatically a defect |
| R05 | Five independent faults / educational fixtures | **PARTIAL overall; safe alternative PASS** | EDU001–EDU005 have unique IDs, exact diagnostics, deterministic independent tests and [host results](../fixtures/demo_fmzytg2f/) | Five safe host mocks are not five discovered kernel vulnerabilities or verified guest fault detections. Legacy opt-in kernel fixtures remain disabled; their blanket non-exploitability is not certified |
| R06 | Minimal reproducer | **PARTIAL overall; fixture reduction PASS** | Five [records](../reproducers/educational/) each reduce 7 steps to 1; exact diagnostic/identity retained over three original/reduced repetitions | Atomic host check sequences, not minimized internal fault mechanics or actual kernel-crash reproducers; no globally shortest arbitrary-input guarantee |
| R09 | Live demonstration | **PARTIAL overall; ordinary QEMU demo PASS** | [Demo](../../scripts/demo_reliability.py) ran ls/echo/forktest/usertests -q, measured fixed valid syscall workloads and isolated host fixtures | Not a live buggy-branch fuzzing/exploit demonstration; real vulnerability discovery remains NOT VERIFIED |
| R10 | Coverage growth graph | **PASS — measured selected hooks** | [Plotter](../../scripts/plot_coverage.py), [graph](../coverage/demo_fmzytg2f/measured_coverage.png); actual union counts 30 → 37 → 39 independently recomputed from raw logs | No full-kernel coverage; synthetic/legacy curves are separate; metadata declarations alone do not prove provenance |
| R11 | Replay demonstration | **PARTIAL overall; fixture replay PASS** | [Replay script](../../scripts/replay_bug.sh); five [fresh replay logs](../replay/educational/), exact identity/diagnostic checks, tamper rejection, deterministic reruns | Host replay never boots QEMU or reproduces a real kernel bug; actual kernel-bug replay NOT VERIFIED |

**Mandatory acceptance: 5 PASS within scope, 4 PARTIAL.** Safe educational
alternatives pass their own tests but are not silently substituted for broader
kernel-bug discovery/reproduction claims.

## Stretch: R07–R08

| ID | Requirement | Final status | Evidence | Missing functionality / limitations |
| --- | --- | --- | --- | --- |
| R07 | Leak detector | **PARTIAL** | Process-owned opt-in accounting in [sanitizer](../../kernel_patches/kcov_san.c), [process lifecycle](../../kernel/proc.c); balanced/imbalanced/retained budgets and 512 host-thread allocation/free pairs pass | Counts, not identity/ownership; explicit scopes only; generic resource hooks not wired to all real subsystems; later process reclamation is outside the exit boundary |
| R08 | Test-case minimizer | **PASS — generic/fixture scope** | [Reducer](../../fuzzer/minimizer.py), [tests](../../tests/test_minimizer.py), five fixture records; deterministic deletion, optional validity/identity guards, exception handling, termination, empty/invalid inputs | Greedy subsequence heuristic, no argument shrinking or global-minimum proof; real kernel-failure reduction not demonstrated |

**Stretch acceptance: 1 PASS within scope, 1 PARTIAL.** Overall: 6 scoped PASS,
5 PARTIAL. None of the 11 requirements is wholly without implementation, but
important kernel-level subclaims remain unverified. This is not 100% acceptance.

## Explicit NOT VERIFIED claims

- Discovering five real vulnerabilities on a buggy kernel branch.
- Real guest corruption/leak fixture detection, actual kernel-crash minimization
  and kernel-bug replay; no guest fault trigger was added or enabled.
- General ASan/double-free/ownership-aware leak coverage, full-kernel CFG coverage
  and multi-hart/concurrent-worker tracing transport.
- Upstream CI execution, all slow guest tests and crash-recovery regression.
- Strict compliance with an assignment handout not supplied for inspection.

See [test summary](test_summary.md), [final report](final_report.md), and
[known limitations](known_limitations.md) for evidence and remaining work.
