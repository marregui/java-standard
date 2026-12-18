# Changelog

## 3.0.0 (2026-12-18)

The final form of the standard: a list of what to do and what not to do, with a `// don't` and a `// do` example for
every rule that code can show (134 examples, each compiled on JDK 25 with `-Xlint:all -Werror`), and the rule prose cut
to what changes what an agent writes or a reviewer reports. A major version: Findings, scopes and classes changed.

- **New rules.** G-1.12 narrowing conversions are checked or clamped; G-4.9 a thread owner that dies says so and
  refuses work; G-7.15 data handed to another thread is published safely, everywhere; G-11.9 an absence is asserted
  after an event that orders it. Three more come from splitting rules that held clauses of two classes: G-8.6 (from
  G-8.4), G-10.13 (from G-10.6), G-11.10 (from G-11.5). Every rule now has one class.
- **Scope.** G-1.4, G-1.7, G-1.11, G-3.3, G-3.4 and G-3.5 bind everywhere the structure is used, not only on hot
  paths. Test sources are never hot path. Conditions reworded: `worker pool`, `incremental parser` (on a named hot
  path), `remote calls` (made or served, loopback included), `messaging` (across a process boundary),
  `shared state across processes` (renamed from `shared state across nodes`), `facades`. G-9.2 binds under `facades`,
  no longer under `configuration interface`.
- **Cost rules bind where measured.** G-1.3, G-3.7 and G-10.7 are findings only where a profile or benchmark shows
  the cost (G-13.10).
- **Findings changed.** G-1.6 (`get` keeps the JDK contract of its name), G-3.6, G-4.2 (factories as well as
  constructors), G-4.4 (a close that can free twice; a closed flag or nulled fields), G-5.7 (text from a child
  process or peer; the contract exemption is in the Finding), G-6.5 (a stack only when the operation ends), G-7.2 (a
  reader of a release-published reference through `VarHandle.get` is a plain read), G-7.6 (a timed `get` relied on
  for its bound on a `ForkJoinPool` worker, fair `Semaphore`, locks, one deadline per close), G-7.7, G-7.11, G-9.2,
  G-9.5, G-10.1 (bands, then the repository's member order), G-10.3, G-10.4, G-10.5 (`length()` only on
  `CharSequence`, `tlXxx` for every static `ThreadLocal`), G-10.8 (every line within the line limit; the header only
  where the Apply section names one), G-10.11 (static imports as one sorted group; a formatter that owns import order
  holds), G-11.5, G-11.8, G-12.1, G-14.12, G-15.2 (a request has an attempt limit; a kept connection reconnects until
  closed, with capped backoff and jitter), G-15.7 (on one host, a check-then-act on a shared file without an OS lock),
  G-16.10 (a `var` with no right-hand side is reported).
- **Checked by changed, no new findings.** G-1.3 and G-3.7 add measure (findings only where measured); G-10.4,
  G-11.7, G-15.13 and G-16.11 are review only (no shipped check runs them).
- **Checked by changed, new review findings.** G-10.10 and G-10.11 add review: a reviewer reports what the config
  cannot.
- **Scope narrowed.** G-14.12 applies only where the Apply section gives the operation a latency budget.
- **Findings removed.** G-16.1 no longer reports a `default` branch over a sealed type: the compiler's exhaustiveness
  check decides. G-16.2 keeps only the cast after a type test.
- **Allowances.** G-3.2, G-4.3, G-5.3, G-7.7, G-9.4, G-10.2 (padding fields), G-13.12, G-14.1, G-14.2, G-15.1,
  G-15.6, G-15.7, G-15.9, G-16.4 (a one-thread serial executor is not a pool).
- **JDK claims corrected** against JDK 25: G-7.6 (a timed `CompletableFuture.get` on a `ForkJoinPool` worker first
  runs the async tasks on that worker's own queue inline, awaited or not), G-7.2 (`VarHandle.get` is the plain mode
  and has no ordering), G-11.5 (parties greater than CPUs - 1, not "2 CPUs or fewer"), G-16.9 (the `restricted` lint
  reports each restricted call at compile time), G-2.1, G-2.3, G-1.7, G-16.12.
- **Examples corrected.** G-11.5 (a worker's `Error` failed nothing), G-4.1 (closed flag per thread count), G-4.2 and
  G-4.3 (the primary failure was lost; a reusable exception thrown again), G-4.5, G-4.7, G-4.9, G-7.9, G-11.6,
  G-13.6, G-14.4, G-14.9, G-15.7, G-15.12 (an HTTP-date `Retry-After`; the caller's deadline), G-16.9, G-1.1 (`DOUBLE_NULL` is tested with `Double.isNaN`), G-3.3 (did not compile), G-1.5, G-5.1, G-7.3, G-16.13.
- **Applying it.** The Apply section gains *member order*, *import order*, *hang limit* (total time, the budget
  included) and *metrics*; a repository
  follows the exact tag it names; a repository on an older JDK lists the rules its JDK cannot express. An audit with
  no change, a line moved unchanged and a hot path named without its measurement are defined.
- **Version policy.** A changed Finding, scope or class, or a config change that fails a build that passed, is a
  major version. A new rule, a withdrawn rule or a new allowance is minor. A wording or example fix that changes no
  verdict is a patch. 2.0.1 to 2.0.3 did not follow this: 2.0.2 changed G-2.1's Finding and 2.0.3 added an allowance
  to G-11.6, both as patches. 2.0.4 is dated 2026-11-02 and was tagged on 2026-11-08.
- **Tooling.** `config/checkstyle/checkstyle.xml`: `LineLength` for every line (`lineLimit`, default 120) and a check
  for `import module`; it requires Checkstyle 14.3.0 or later. `tools/rules.py --check` also fails when the version
  line differs from this file's first heading, when a rule id is missing from `tools/released-ids.txt`, on an empty
  Finding and on a rule heading at the wrong level; `RULES.md` gains a `Lines` column. `tools/check_fixtures.py`
  runs Checkstyle on `tools/checkstyle-fixtures/` in CI, and a tag must equal the version line.

## 2.0.4 (2026-11-02)

- The version line of `STANDARD.md`, and with it the header of `RULES.md`, still read 2.0.1 at the 2.0.2 and 2.0.3
  tags. Both now name the release. No rule changed.
- `tools/rules.py`: options through `argparse` (`--root` added for tests), rules as records, UTF-8 reads and writes,
  failures on stderr; `tools/test_rules.py` covers it and runs in CI. `RULES.md` is generated unchanged.
- G-7.6, G-7.8, G-11.5: one paragraph each on a JDK behaviour that defeats the rule's usual form: a timed
  `CompletableFuture.get` on a `ForkJoinPool` worker can run the awaited task inline and miss its timeout; a fair
  `Semaphore`'s untimed `tryAcquire()` barges; barrier parties on the common pool block until the barrier times
  out on a runner with 2 CPUs or fewer. No
  title, scope, class or Finding line changed.

## 2.0.3 (2026-10-31)

- G-11.6: the Finding reported every `Closeable` outside `try`-with-resources, so the per-class fixture its title asks
  for (opened in `@BeforeAll`, closed in `@AfterAll`) was a finding. The Finding now exempts a per-class fixture
  closed in `@AfterAll` or by an extension, and the text says how `@AfterAll` closes a fixture whose start failed.
  The title wins over the Finding it contradicted; no other rule changed.

## 2.0.2 (2026-10-31)

Corrections found by applying the standard to a whole repository; no rule ID, scope, class or Finding line changed.

- G-1.5: the example's `int` mixer was a single multiply folded by `h ^ (h >>> 16)`, which still clusters keys strided
  by a large power of two (1,024 keys spaced 2^24 fell into 8 of 2,048 slots) and was mislabelled Fibonacci hashing;
  it is now the murmur3 finaliser, and the text says why a single multiply is not enough.
- G-2.1: the `Window` example now implements `toString()` as `CharSequence` requires; the Finding's list of contract
  breaks names it.
- G-2.5: overriding `getStackTrace()` does change what loggers that render through it print (Logback).
- G-7.3: HotSpot may place a subclass field of 4 bytes or less in a gap of its superclass's layout (offset 12 on
  JDK 25), so "superclass fields first" is qualified and the padded hot field is a `long`.
- G-7.7: `notify` publishes through the monitor both sides hold; only a flag read outside it is unsafe.
- G-10.2: the text and the Checkstyle comment name what `FinalLocalVariable` does not report (fields,
  `try`-with-resources variables, multi-catch parameters, basic-`for` initialisers): checked by review.
- G-10.11: the JDK group is the packages the JDK's modules export (`org.w3c.dom`, `org.xml.sax`, `org.ietf.jgss`,
  `sun.misc`, `sun.reflect`, `netscape.javascript` and the exported `com.sun` packages), not every `com.sun` package; `checkstyle.xml`'s `standardPackageRegExp` follows.
  A file that imports `org.w3c.dom` or `org.xml.sax` among third-party imports is now reported.
- G-11.5: the example interrupts every worker, then joins each with a bound, in `finally`, and asserts finished and
  stopped in one assertion after it, so a stuck worker no longer replaces the primary failure or leaves the other
  workers running.
- G-14.11: the JDK's `default` and `profile` settings record environment variables, system properties and the
  command line (`jdk.JVMInformation`); the recording is written owner-only and handled as a secret.

## 2.0.1 (2026-10-30)

- `config/checkstyle/checkstyle.xml` checks G-10.2 as written. `FinalParameters` reported every parameter without
  `final`, including one reassigned in the body, which the rule leaves bare; `FinalLocalVariable` now checks
  parameters (`PARAMETER_DEF`), reporting only those never reassigned and none of a method without a body.
  `FinalLocalVariable` also reported a local declared without an initialiser and assigned later, which the rule
  leaves bare; a `SuppressionXpathSingleFilter` leaves those out. Catch parameters are now checked by the build, not
  left to review. No rule text changed except G-10.2's sentence on which checker reports what.

## 2.0.0 (2026-10-30)

- Written for coding agents first: every rule is one block with its scope, the principles it follows from, how it is
  checked (build, test, measure, review), its class (*defect* blocks a merge on changed lines and where the change
  makes it reachable; *rule* blocks only on changed lines) and a Finding line that says what counts as a violation. `RULES.md`, generated from the standard and
  checked by CI, lists every rule in one table.
- Front matter: how to read a rule, a closed list of scopes with a table of *skip unless* conditions, how agents apply
  the standard (load order, a repository without an Apply section, precedence, changed lines, sweeps, reporting),
  how to dispute a rule.
- §0 Principles P1–P7, from which the rules follow and which decide where no rule applies.
- New sections: §13 Changing existing code (G-13.1–G-13.12), §14 Observability (G-14.1–G-14.11), §15 Distributed
  systems (G-15.1–G-15.13), §16 Current Java on the JDK 25 baseline (G-16.1–G-16.12). New rules in existing sections:
  G-5.7 (no meaning from message text), G-7.12 (locks never assumed reentrant or held across callbacks), G-7.13
  (`volatile` fields name their threads).
- §12 adds the JDK version, preview features, doc-comment form, nullability library, licence header, logging, test
  framework, subsystem entry points, configuration type and latency budgets to a repository's Apply section.
- Changed rules (IDs unchanged): G-1.5 mixes keys before masking; G-1.7 fails instead of returning less capacity;
  G-2.2 folds case only for letters; G-2.5 allows the `-ea` swap only where the pool's tests also run with `-da`; G-3.6 `@Transient` renamed
  `@NotRetained`; G-4.2 closes through a method no subclass overrides; G-4.3 never drops an `Error` from cleanup and
  keeps a writer's close failure an `IOException`; G-4.7 allocates from an `Arena`; G-5.1 example captures a trace
  only under `-ea` and passes the `serial` lint; G-6.1–G-6.4 apply only with a hot-path logger of the repository's
  own; G-7.2 uses `VarHandle` only and names the store-load handshake; G-7.3 pads 128 bytes; G-7.7 says how to wake
  I/O; G-7.8 applies to hot paths and prefers snapshots and optimistic reads; G-10.1 keeps order where initialisers
  depend on it; G-10.5 test methods are named for the behaviour, not `testXxx`; G-10.7 exempts non-capturing lambdas;
  G-10.8 wraps only signatures over the line limit the Apply section names; G-10.10 runs doclint without `missing`; G-14.1 is off hot paths;
  G-15.1 propagates deadlines; G-15.7 requires a fencing token; G-15.9 is compatible in both directions. Findings
  of many rules narrowed so they can be decided at the site. Examples follow the everywhere rules.
- Conformance: a rule *not applied yet* is not waived; G-12.1 requires an Apply section (site: the repository root);
  defaults hold where the Apply section gives no value.
- One class per rule: mixed rules split into G-1.11 (`keyIndex` after a mutation), G-4.8 (`free` helper), G-7.14
  (thread names), G-14.12 (stall measurement), G-14.13 (time units), G-15.14 (stated delivery semantics), G-16.13
  (virtual threads bounded before creation, permits released).
- Concurrency: G-7.2 requires an acquire read of a release-published reference; G-7.6 a predicate loop around every
  wait; G-7.7 a visible halt flag written before the wake-up; G-16.4 moves blocking file I/O off virtual threads
  (measured: no carrier compensation on Temurin 25); G-16.5 shows how to rebind a scoped value in a task.
- Contracts: G-2.1's `Window` honours `CharSequence`; G-5.1's exception overrides `getMessage()`; G-10.6 allows a
  default only where it is correct for every implementation; G-4.3 defines a writer's close failure on both paths;
  G-4.7 and G-16.9 share one policy for GC-freed native memory; G-16.6 applies to `java.util` collections.
- Consistency: every title states its rule in one line; section scope summaries match their rules; claims about which
  tool checks a rule match the tools (`config/checkstyle/checkstyle.xml` now checks G-10.2, G-10.8 and G-10.11, tested
  with Checkstyle 14.3.0; a missing `@Override` is left to review or Error Prone).
- Static imports go last (G-10.11), for every repository; test methods are named for the behaviour they prove (G-10.5).

## 1.0.0 (2026-10-30)

- The rules of the high-throughput guidelines of 2026-09-21, IDs unchanged, each section with its scope: everywhere,
  hot path, or *skip unless*.
- New rules: G-6.5 (`System.Logger` off the hot path), G-7.10 (threads have an owner, a name and a kind), G-7.11
  (nothing blocks a thread that owns latency), G-10.9 (no tool or review finding named in code), G-10.10 (warnings are
  errors, doclint), G-10.11 (single-type imports in three groups: JDK, third-party, project; checked by the build), G-10.12 (a number says where it came from),
  G-11.7 (`///` test documentation), G-11.8 (tests never touch the user's data).
- §12 replaced by how a repository applies the standard.
