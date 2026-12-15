# Interface review and five safe fixture controls

## Task A: observed source contracts

- `fuzzer/grammar.py` and `xv6_runner.py` validate operation shapes, supported
  arities, integer types, operation count, paths and wire/text capacities. The
  guest `user/fuzzexec.c` validates the entire file before executing a scenario,
  including truncation, trailing bytes, unknown opcodes and embedded-NUL paths.
- `qemu_runner.py` rejects invalid deadlines, control characters, command sizes,
  CPU configuration and malformed regexes. It uses argument arrays, snapshot
  disks, deadlines and terminate/kill/reap cleanup. QEMU exit status remains
  distinct from guest status. Tests cover premature exit, timeouts and killing
  an unresponsive mock process.
- `xv6_runner.py` bounds build/image subprocess times, uses temporary private
  images and validates ordered guest return records. TemporaryDirectory cleanup
  occurs on success/errors. Children exit instead of replaying a scenario suffix.
- `fuzzer/results.py` and the campaign preserve origin/coverage_kind, rejecting
  mixed simulation and QEMU observations, including minimizer probes. Trap PCs
  are not interpreted as selected-hook coverage. No new coverage data was
  generated or claimed during this fixture-control validation.
- `fuzzer/runner.mk` links a separately forced mask-zero fixture object into the
  instrumented kernel. Normal defaults remain mask zero. No guest fixture hook,
  security bypass or kernel behavior was added by this change.
- `kernel_patches/fuzz_cov.c` validates process-slot bounds, active PID, paired
  operation control, and buffer counts before access/export. Lifecycle resets
  run through process allocation/reaping; resource scopes end while exit stacks
  remain alive. Compiler tracing is limited to sysproc/sysfile copies.

### Limitations, not blanket verification

QEMU execution is time-bounded, and scenarios/PC buffers have explicit size
limits. Captured stdout is accumulated without a total byte cap; a campaign has
no global deadline or minimizer-probe budget. Therefore the entire framework is
not claimed memory/runtime-bounded under arbitrary hostile input. FD modeling
assumes acquisitions succeed; legitimate calls may block. Console record
interleaving with concurrent tracked workers is not validated. Process-name
gating is not authentication. No full-kernel coverage or universal memory safety
is claimed. This review made no Python/guest/kernel runner changes.

## Task B: negative controls use the same checks

The opt-in `run_fixture(id, enabled=True, fault=False)` path passes valid mock
state through each fixture's existing detection logic. The default enabled flag
remains false; fault must be a real boolean. No real free, out-of-bounds access,
overflowing native arithmetic or leak is performed.

| ID | Fault condition | Valid control | Observed control |
| --- | --- | --- | --- |
| EDU001 | Owned mock poison byte changed | All 64 bytes retain poison | detected=false, empty diagnostic |
| EDU002 | Length 65 exceeds capacity 64 | Exact capacity 64 | detected=false, empty diagnostic |
| EDU003 | Token already released | First bookkeeping release succeeds | detected=false, empty diagnostic |
| EDU004 | uint64 multiplication would overflow | Largest even non-overflowing product | detected=false, empty diagnostic |
| EDU005 | Allocated 2, released 1 | Allocated 2, released 2 | detected=false, empty diagnostic |

Each control has an independent named test, runs repeatedly, and confirms it
does not alter the subsequent fault outcome. Existing exact fault diagnostics,
identity-preserving minimization and replay remain compatible. Actual results:
[valid_control_results.json](../fixtures/valid_control_results.json).

## Fresh checks

- Full Python suite: **76 passed, 227 subtests passed**, 13 dependency warnings,
  exit 0; [log](../logs/interface_controls/pytest.log).
- Five C harness configurations: all passed with UBSan, exit 0;
  [log](../logs/interface_controls/c_tests.log).
- Editor diagnostics and `git diff --check`: no errors.
- No QEMU boot or kernel rebuild was needed for these host-only changes; earlier
  actual guest observations are historical, not newly rerun here.

**These synthetic fixtures and their controls are not real kernel vulnerabilities
or evidence of discovering five kernel bugs.** Existing local files were
preserved; no commit, push or merge was performed.
