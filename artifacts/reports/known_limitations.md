# Known limitations and unverified scope

## Original objective versus educational alternatives

The assignment handout was not supplied. IDs are interpreted from the user's
R01–R11 descriptions. Five safe mock diagnostics, ordinary QEMU regression,
fixture minimization and replay are implemented; these are **not five discovered
kernel vulnerabilities**, live buggy-branch exploration or real crash reproducers.
Legacy kernel fixtures contain intentional operations when explicitly enabled;
default masks remain zero, and no blanket non-exploitability claim is made for
their enabled state. No guest fixture trigger was added.

## Generator, execution and reduction

- Eight built-in syscall scenarios; FD tracking assumes successful acquisition
  and lowest-free allocation. Paths/flags/failure can invalidate that assumption.
  Only the parent continues generated operations; fork children exit and are reaped.
- Nonempty random workloads may legitimately block or kill/fault the user process.
  Timeouts and guest failures are observations/candidates, not proof of kernel defects.
- Binary input and text/operation limits are independent; raw integer arguments
  follow the native low-bit ABI and do not guarantee successful calls.
- The deletion reducer is deterministic for deterministic, fresh-state callbacks;
  it preserves the supplied identity/validity condition, not hidden dependencies.
  No argument shrinking or global-minimum proof. Fixture reduction treats each
  fixture invocation as atomic and validates single-deletion minimality only.

## Measured coverage

- Only compiler sites in sysproc/sysfile copies are traced. Calls into allocator,
  filesystem, scheduler or drivers do not instrument those implementations.
- 256 retained PCs per operation; full buffers drop later hits. Inspect `dropped`.
  Actual fixed-workload runs observed zero drops, not a guarantee for other inputs.
- Adjacent retained-PC pairs are observed selected-hook transitions, not full
  machine CFG edges, unique executed instructions or a coverage percentage.
- Process-owned state/reset/PID checks prevent ordinary slot carryover. The
  supported transport uses one hart/worker; record interleaving under concurrent
  tracked workers and interrupt-path instrumentation is not validated.
- Live prefixes can survive a timeout without complete dumps. Panic export is
  best effort; host mocks are not proof of every actual guest panic path.
- Trap `sepc` is diagnostic only. Provenance CSV metadata is not independent
  authentication; actual raw guest records must be retained/rechecked.
- The historical simulator graph uses synthetic labels despite its legacy axis
  wording. It remains separated under simulation_legacy and is not measured data.

## Poison and resource accounting

- Poison integrity is checked on allocator reuse, excluding the free-list link.
  Reads-after-free, same-poison writes, metadata corruption, overwritten evidence,
  general live-object overflow and double free can escape this mechanism.
- Global totals include boot-time frees; they are not outstanding-allocation
  counts. Atomic reads are not a transactional pair; counter overflow is not a
  supported diagnostic workload.
- Opt-in process scopes count events, not resource identities/owners. Unrelated
  allocations/frees can cancel. Persistent resources need explicit budgets.
  Generic resource hooks are not wired throughout the live kernel.
- Exit ends a scope after descriptor/cwd cleanup but before later page-table and
  process reclamation. Host pthread tests do not test the xv6 scheduler or SMP.

## Test, dependency and delivery limits

- Final full Python tests and C harnesses pass, as do ordinary `usertests -q`
  and fixed measured workloads. This does not establish all slow guest tests,
  crash recovery, upstream CI or a random adversarial campaign.
- Current verified packages: NumPy 1.26.4, Matplotlib 3.8.4, pytest 9.2.0 and
  Pyparsing 3.3.3 on Python 3.10.12. The optional plot requirement pins differ;
  a new installation from those pins was not executed. `pip check` is clean in
  the existing environment. Thirteen dependency deprecation warnings remain.
- Demo `--skip-build` relies on caller-prepared mask-zero binaries; the final
  demo used its default incremental mask-zero build, recording the build log.
- `kernel/fuzzkernel` was already tracked upstream in this checkout. The build
  modifies it; ignore rules cannot untrack it. It is unstaged/uncommitted. A
  reviewed tracking cleanup is required before any future commit; no index
  removal, destructive Git operation, commit, push or merge was performed.
- Common credential/cache/environment patterns are ignored; the handoff is not
  an exhaustive secret audit. No credential file is intentionally added or read.

## Remaining work

Agree the original rubric and safe substitutions; separately authorize any
real buggy-branch work. Add guest-level real-failure evidence if required,
broader/serialized tracing, ownership-aware accounting, fresh-install and CI
validation, slow/crash suites, and reviewed generated-binary tracking cleanup.
