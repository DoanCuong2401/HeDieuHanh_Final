# Tasks C, D and G: fresh educational validation

No kernel source, guest fixture trigger or security bypass was added. Existing
source changes were preserved. The current checks use prebuilt mask-zero guest
binaries and host-only fixture state; no clean rebuild, commit or push occurred.

## C. Identity-preserving minimization

| Fixture / category | Original length | Minimized length | Reduction | Diagnostic identity |
| --- | --- | --- | --- | --- |
| EDU001 mock poison mismatch | 7 | 1 | 85.714286% | Preserved |
| EDU002 mock bounds validation | 7 | 1 | 85.714286% | Preserved |
| EDU003 duplicate-release bookkeeping | 7 | 1 | 85.714286% | Preserved |
| EDU004 checked arithmetic overflow | 7 | 1 | 85.714286% | Preserved |
| EDU005 resource-accounting imbalance | 7 | 1 | 85.714286% | Preserved |

The [per-fixture records](../reproducers/tasks_cdg/) contain the complete original
and minimized sequences, both lengths, computed reduction percentage, expected
diagnostic category, canonical expected diagnostic and actual result. Three fresh
observations of both sequences confirm exact `(origin, fixture ID, diagnostic)`
identity. Removing the target can expose a different decoy failure; the reducer
rejects that substitution. Single-deletion minimality is checked.

These are sequences of **atomic host checks**, not minimized memory operations,
kernel syscall arguments or actual kernel crash reproducers. Reduction is
`100 * (original_length - reduced_length) / original_length`, rounded to six
decimal places. No globally shortest arbitrary-input claim is made.

## D. Resource accounting and normal cleanup

Reviewed `kernel_patches/kcov_san.c`, `kernel/proc.c`, allocator hooks and the
existing C harnesses. Task begin initializes counters and expected net deltas;
task end detaches before warnings. Nested/wrong-process scopes are rejected;
completed scopes cannot report twice. Process allocation/reaping clears the
scope pointer, and exit ends an active scope while its stack remains alive.

Actual host checks passed balanced allocation/release, retained-resource budgets,
negative expected deltas, controlled page imbalance, excess release, repeated
scopes and **512 balanced allocation/free pairs across four host threads**.
No warnings were emitted for balanced host-thread scopes. The EDU005 valid
control also emitted no diagnostic; its controlled imbalance retained the exact
expected diagnostic. All five [valid controls](../fixtures/tasks_cdg/) passed.

Fresh ordinary three-hart QEMU ran ls, echo hello, forktest and usertests -q.
It printed `fork test OK` and `ALL TESTS PASSED`, exited zero without timeout,
and preserved the normal disk. **Zero resource-accounting warnings were observed.**
See [accounting observation](tasks_cdg_accounting.json),
[normal console](../logs/demo_o0px8am3/normal_console.log) and
[demo summary](demo_o0px8am3/summary.json).

### Accounting limitations

Ordinary syscalls are not all wrapped in accounting scopes, so warning absence
does not establish absence of leaks or all possible false positives. Accounting
counts events attributed to the executing process, not object identity/ownership;
unrelated allocations/frees can cancel. Persistent resources require budgets.
Exit scope completion precedes later page-table/process reclamation. Generic
resource hooks are not integrated into all live subsystems. Host threads do not
validate the xv6 scheduler/SMP. Global boot allocation/free totals are not leak
counts; no claim of kernel-wide leak freedom or universal no-false-positive
behavior is made.

## G. Deterministic saved-record replay

Each [replay record](../replay/tasks_cdg/) includes fixture ID, input data, source
case path, expected ID/diagnostic, actual result, stdout/stderr, execution status,
exit code and reproducibility status for **three separate shell replay runs**.
All five fixtures passed 3/3, with identical output, preserved identities and
`kernel_bug_reproduction=false`. Each shell replay additionally reruns both
original and reduced sequences three times using fresh mock state. Replay checks
canonical diagnostics, stored evidence and ordered subsequence/length claims;
saved PASS flags alone are not trusted. Existing tamper-rejection tests pass.

Example from the repository root, with the existing environment activated:

```sh
bash scripts/replay_bug.sh artifacts/reproducers/tasks_cdg/EDU001.json
```

**Synthetic fixture replay is not real kernel bug reproduction, and detecting
these five fixtures is not discovering five actual kernel vulnerabilities.**

## Fresh test results

- Full Python suite: **76 passed, 227 subtests passed**, 13 dependency warnings,
  exit 0, 3.53 seconds: [log](../logs/tasks_cdg/pytest.log).
- Five C harness configurations with UBSan: all PASS, exit 0:
  [log](../logs/tasks_cdg/c_tests.log).
- Ordinary QEMU and fixed measured-workload demo: PASS, exit 0:
  [workflow log](../logs/tasks_cdg/demo.log).
- No new measured coverage is inferred from fixture results; simulation and
  genuine selected-hook observations remain separate.
