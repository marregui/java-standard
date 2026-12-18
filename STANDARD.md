# Java Coding Standard

Version 3.0.0, 2026-12-18. JDK 25 baseline.

This standard is a list of what to do and what not to do when Java is written, changed and reviewed, with examples.
Its first readers are coding agents (Claude, Codex); its second readers are the engineers who own the code and who
will dispute it. Every rule is written so that an agent can apply it without guessing and a human can check why it
exists. Every example is original and names no codebase.

## How to read a rule

Each rule is one block:

```text
### G-<section>.<n> <the rule, stated in one line>

**Scope:** <scope> · **From:** <principles> · **Checked by:** <build, test, measure, review> · **Class:** <defect | rule>

**Finding:** <what, found in code, violates the rule>

<the detail, and a // don't and // do example>
```

- **ID.** `G-<section>.<n>`. IDs are never renumbered or reused; a withdrawn rule keeps its heading and says
  *Withdrawn in <version>* with the reason. Cite rules by ID in reviews, commit messages and, where a choice would
  otherwise surprise the reader, in a comment.
- **Scope.** One of four values. *Everywhere*: every module and every thread, tests included. *Everywhere except hot
  path*. *Hot path*: code that runs per event, per row, per message or per frame at rates where an allocation, a boxed
  value, a lock or a megamorphic call shows in a profile. Each repository names its hot paths in its Apply section
  (*hot paths*), with the measurement that put them there; no other code is hot path. A hot path named without its
  measurement is a hot path; the missing measurement is noted once in the report and is not a finding. Test sources
  are never hot path, except a benchmark the Apply section names. *Skip unless <condition>*: the rule applies only
  where one of the conditions in the table below holds. A section's opening line summarises the scopes of its rules;
  the rule's own Scope line decides.
- **From.** The principles of §0 the rule follows from. When no rule covers a case, the principles decide.
- **Checked by.** *build*: the compiler, Checkstyle or doclint fails the build. *test*: a test or a checker run by CI.
  *measure*: a benchmark or a profile decides. *review*: a reader decides, using the Finding line. *build* holds only
  where the repository's build runs the check; where it does not, the rule is checked by review and the Apply section
  says so (*applied*).
- **Class.** *Defect*: a violation causes a wrong result, a leak, a hang, data loss or a security exposure; it blocks a
  merge on changed lines and wherever the change makes it reachable, and one found elsewhere is reported with its site
  (G-13.3) without blocking. *Rule*: a violation costs readability, cost or consistency; it blocks only on changed
  lines. Every rule has one class.
- **Finding.** The condition that makes a site a violation. A site that does not meet it is not a finding, however it
  looks. When writing code, the whole block binds; when reviewing, only the Finding line does.

| Condition (*skip unless*) | Holds where |
|---|---|
| native memory | the code allocates memory outside the Java heap |
| worker pool | threads take jobs from a queue, counter or ring the code owns, on a named hot path, whether long-lived or forked per call |
| resumable I/O | the code parks a request on a socket and resumes it later from a state field |
| incremental parser | the code parses input that arrives in pieces, keeping its position between calls, on a named hot path |
| pooled contexts | the code reuses per-connection or per-request context objects from a pool |
| configuration interface | the repository's Apply section names a configuration interface of its own |
| hot-path logger | the Apply section names an asynchronous logger of the repository's own for hot paths |
| tracked resources, facades, assertion builder | the repository has, of its own, what the rule names: a test harness that tracks resources, a facade for the clock, the file system or randomness, or an assertion builder (an assertion library such as AssertJ is not one) |
| long-running service | the code runs as a process that stays up and is operated (a server, a daemon, a desktop application) |
| remote calls | the code calls another process over a socket, loopback included, or serves such calls |
| messaging | the code produces or consumes messages that cross a process boundary through a queue, broker or log |
| shared state across processes | more than one process acts on the same data and one of them must act alone |
| persisted or wire formats | the code writes data another process or a later version reads |
| batch or fan-out calls | one call acts on several items or several peers |
| native code | the code calls native functions |
| latency budget | the Apply section gives the operation a latency budget, or it runs on a hot path |

[`RULES.md`](RULES.md) lists every rule in one table (ID, title, scope, class, check, finding), generated from this file and
checked by CI. Load it first; read a rule's full block before applying it or reporting against it.

## How agents apply this standard

1. **Read the repository's Apply section first** (§12). A site that follows a recorded departure from a rule of class
   *rule* is not a finding, and code written there follows the departure; a departure from a rule of class *defect*
   does not clear a finding (step 4). A rule listed as *not applied* yet is not waived: findings against it are still
   reported. **A repository with no Apply section**: apply the rules scoped *everywhere* and *everywhere except hot
   path*, and the *skip unless* rules whose condition the code shows on its own; treat no code as hot path; report the
   missing Apply section once, as the first finding.
2. **Read before writing** (G-13.1). Read the class, its package, its callers and the module's shared helpers; reuse
   what exists and follow the surrounding idiom (G-13.2).
3. **Decide the scope of the code at hand.** Hot-path rules apply only to the hot paths the Apply section names. When
   code looks hot but is not named, apply the everywhere rules, and say in the report which measurement would decide.
4. **Precedence when rules pull apart.** Rules of class *defect* first; then the repository's recorded departures; then
   the other rules of this standard, where on a named hot path a hot-path rule wins over an everywhere rule and
   otherwise the narrower scope wins; then the surrounding code's idiom; then taste. A rule never justifies a change
   that breaks behaviour, a test or a public contract; a rewrite that could change behaviour (an exception type,
   mutability, null handling) is made only where every caller is in the change.
5. **New code follows the standard; changed lines follow it unless G-13.2 keeps the file's idiom.** *Changed lines*
   are the lines a diff adds or modifies; context lines are not, and neither is a line moved unchanged (a file or
   member moved or renamed, detected as such). A new file or a new type follows the standard. An improvement outside
   the changed lines needs the evidence G-13.3 asks for, and goes into its own commit.
6. **Sweeps over existing code are mechanical** (G-13.9). Adding `final` (G-10.2), reordering imports (G-10.11) and
   similar changes to lines the task does not otherwise change are made by a tool, proven by the build and committed
   alone. New and changed lines are written to the rule directly.
7. **Report against the Finding line, with evidence.** A finding names the rule ID, its class, the site as `path:line`,
   the failure sequence or the cost it causes, and the change that resolves it. No finding without a site; a finding
   about the repository as a whole (G-12.1) names the repository root. A concern no rule covers may cite a principle;
   it never blocks a merge and is reported once per change, not per site. An audit with no change reports every site
   that meets a Finding, with its class; none blocks. A Finding that names a change (§13) is reported as not checked
   in an audit without history.
8. **Never claim a check you did not run.** "Builds", "tests pass", "faster" and "no allocation" are claims; each one
   names the command or the measurement that showed it.
9. **When a rule does not fit, say so instead of bending the code.** Name the rule and the reason, and propose a
   departure for the Apply section or a change to this standard.
10. **Examples are idiom.** Every example in this standard follows the rules scoped everywhere; an example that does
    not is a defect of the standard, to be reported as an issue, not copied.

## How to dispute a rule

Open an issue titled `G-<section>.<n>: <the claim>` with the evidence: code, a measurement, or a case the rule gets
wrong. A rule changes by a pull request that updates this file, `RULES.md` and `CHANGELOG.md`. A changed Finding,
scope or class, or a config change that fails a build that passed, is a major version. A new rule, a withdrawn rule or
a new allowance is minor. A wording or example fix that changes no verdict is a patch. A rule two repositories depart
from in the same way is a candidate to change here.

---

## 0. Principles

The rules follow from these. When the rules are silent, an agent applies the principle and names it (step 7: such a concern never blocks).

**P1 The reader comes first.** Code is read far more often than it is written, by people and agents that did not
write it. From the code alone a reader tells what it does, what it owns, what changes and why a surprising choice was
made. Names, `final`, small types and comments that say why exist for that reader.

**P2 First principles, with evidence.** A design follows from the constraint it serves (event rates, latency budgets,
data sizes, failure modes), measured, not from habit or fashion. Every threshold, capacity and timeout says what set
it. A claim about performance or behaviour carries the measurement or the test that shows it.

**P3 Correct first; fast where it is measured to matter.** Correctness is not traded. Speed is designed in where the
hot path is (data layout, allocation, contention) and not imposed elsewhere at the reader's expense; the hot-path rules
apply only on the hot paths the Apply section names.

**P4 Respect existing code; leave it better when the gain is shown.** The code in place encodes decisions. A change
follows its idiom, and improves what it touches only when the gain is demonstrated (a test, a measurement, a removed
duplicate or defect) and is worth the diff a reviewer has to read.

**P5 Optimise for the lifetime cost.** One idiom per concept, one owner per resource and thread, no duplication, no
surface nobody asked for. A design that is cheaper to change, review and operate for years beats one that is quicker
to write today.

**P6 Observable by design.** A system says what it is doing, how long it takes and where it waits, cheaply enough to
stay on in production: logs that tell an operation's whole story, metrics with a reader, bounds that show their usage,
events a profiler can read.

**P7 The language as it is today.** Current Java states intent better than older forms: closed hierarchies, records,
patterns, virtual threads, scoped values. Use them where they say more with less, within the hot-path rules, and not
as fashion.

---

## 1. Data on the hot path

*Scope:* hot path, except G-1.4, G-1.7, G-1.11 and G-1.12, which bind everywhere: any code that uses the structure (a
primitive collection, a growable array, an object pool of the repository's own) or the conversion.

### G-1.1 Primitives, never boxes

**Scope:** hot path · **From:** P3 · **Checked by:** review · **Class:** rule

**Finding:** A boxed number (`Integer`, `Long`, `Double`) or an `Optional` as a field, parameter, return value or collection element on a hot path.

Absence is a sentinel of the primitive type, not `null` and not `Optional`: `INT_NULL = Integer.MIN_VALUE`,
`LONG_NULL = Long.MIN_VALUE`, `DOUBLE_NULL = Double.NaN`. Widening keeps nullness (`v == INT_NULL ? LONG_NULL : v`).
`DOUBLE_NULL` is tested with `Double.isNaN(v)`, never `==`; where a computed NaN must differ from null, keep a null
bit beside the value.

```java
// don't
private Optional<Instant> start = Optional.empty();
private final Map<String, Long> countsByName = new HashMap<>();
// do
private long startNanos = LONG_NULL;                       // LONG_NULL: no start yet
private final ObjLongHashMap<String> countsByName = new ObjLongHashMap<>();
```

### G-1.2 Two sentinel families, kept apart

**Scope:** hot path · **From:** P1, P3 · **Checked by:** review, test · **Class:** defect

**Finding:** One constant used both as a collection's "no entry" value and as the domain's null, or a `get()` on a collection whose payload can equal its no-entry value.

A collection's no-entry value (`-1` by default) and the domain's null (`MIN_VALUE`) are different constants. Where
the payload can take the no-entry value, the collection takes another in its constructor, or the caller uses the
two-step `keyIndex()` / `valueAt()` API (G-1.5) instead of `get()`.

```java
// don't: a stored delta of -1 reads as "no entry"
final long deltaNanos = deltas.get(threadId);
// do
final int i = deltas.keyIndex(threadId);
final long deltaNanos = i < 0 ? deltas.valueAtQuick(i) : LONG_NULL;
```

### G-1.3 Primitive-specialised collections, one class per key/value shape

**Scope:** hot path · **From:** P3 · **Checked by:** review, measure · **Class:** rule

**Finding:** A `java.util` map, set or list with boxed keys or values, or an iterator, on a hot path, where a primitive-specialised replacement is measured to be faster (G-13.10).

`IntList`, `LongList`, `IntIntHashMap`, `LongObjHashMap<V>`, `CharSequenceObjHashMap<V>`: one class per key/value
shape over flat `int[]` or `long[]` storage, iterated by an indexed loop. Prefer the primitive map where it measures
faster.

```java
// don't
final Map<Long, ThreadState> byThreadId = new HashMap<>();
for (final ThreadState state : byThreadId.values()) { consume(state); }
// do
final LongObjHashMap<ThreadState> byThreadId = new LongObjHashMap<>();
for (int s = 0, n = byThreadId.slots(); s < n; s++) {
    if (byThreadId.hasKeyAtSlot(s)) { consume(byThreadId.valueAtSlot(s)); }
}
```

### G-1.4 An object list releases its references on `clear()` and `remove`

**Scope:** everywhere · **From:** P3 · **Checked by:** review, test · **Class:** defect

**Finding:** An object list whose `clear()` or `remove` keeps references to released elements. (A `java.util` list on a hot path is G-1.3.)

`remove` nulls the vacated slot; `clear()` nulls every used slot. A primitive list's `clear()` only resets the
position; where stale values matter, use `clear(int)` or fill them.

```java
// don't: the array still holds every element after clear()
@Override
public void clear() { pos = 0; }
// do
@Override
public void clear() { Arrays.fill(buffer, 0, pos, null); pos = 0; }
```

### G-1.5 Hash maps use open addressing, a power-of-two table, mixed keys and backward-shift delete

**Scope:** hot path · **From:** P3 · **Checked by:** review, test · **Class:** rule

**Finding:** A get-then-put pair that hashes twice, tombstone deletion, a non-power-of-two table, or keys masked without mixing where the javadoc does not state the range is dense. (A `keyIndex` result used after a mutation is G-1.11.)

`keyIndex(k)` probes once and returns the free slot (`>= 0`) or `-index - 1` for a present key, so get-or-insert
costs one hash and no entry object. The table is a power of two sized from `capacity / loadFactor` (0.5 by
default); a `free` counter decremented on insert makes the rehash check one comparison. Delete shifts back the keys
probed past the freed slot. Keys are mixed before masking, because a mask keeps only the low bits and keys that
share them (strided ids, addresses) form one probe cluster: object hash codes with `h ^ (h >>> 16)`, `int` keys with
the murmur3 finaliser `fmix32`, `long` keys with a 64-bit multiply-xorshift. Only a key range the javadoc states is
dense and sequential is masked directly. The no-entry key cannot sit in the table: a map whose keys may take it
keeps that key in a slot and flag of its own, or takes its `noEntryKey` in the constructor. `contains(k)` is
`keyIndex(k) < 0`, with `excludes(k)` beside it. Where iteration order matters, keep a parallel `ObjList` of keys.

```java
// don't: two probes
if (counts.contains(k)) {
    counts.get(k).increment();
} else {
    counts.put(k, newCounter());
}
// do: one probe names the slot either way
final int i = counts.keyIndex(k);
if (i < 0) {
    counts.valueAtQuick(i).increment();
} else {
    counts.putAt(i, k, newCounter());
}
```

### G-1.6 `Quick` methods check with `assert` only, `Quiet` returns a sentinel, `get` keeps the JDK contract of its name

**Scope:** hot path · **From:** P1 · **Checked by:** review · **Class:** rule

**Finding:** A `Quick` method that checks at run time, a method that skips its check without the `Quick` suffix, or a method named as a JDK collection method (`get`, `getFirst`, `getLast`) that breaks that method's JDK contract: a list's that returns a sentinel where the JDK throws, or a map's `get` that throws where the JDK returns `null`.

`Quick`: the caller has proven the precondition, and the method checks it with `assert` only. `Quiet`: the method
returns the sentinel instead of throwing (`getQuiet`, `parseIntQuiet`, `indexOfQuiet`). A list's `get(i)`,
`getFirst()` and `getLast()` throw on a bad index or an empty list; a map's `get(k)` returns the map's no-entry value
where the JDK returns `null` (G-1.2). Maps follow the same triad: `valueAt(i)` checks the sign, `valueAtQuick(i)`
does not.

```java
// don't: a list's getLast that answers a sentinel when empty
public long getLast() { return pos > 0 ? data[pos - 1] : noEntryValue; }
// do
public long getLast() {
    if (pos == 0) { throw new NoSuchElementException("list is empty"); }
    return data[pos - 1];
}
public long getLastQuiet() { return pos > 0 ? data[pos - 1] : noEntryValue; }
public long getQuick(final int index) { assert index >= 0 && index < pos; return data[index]; }
```

### G-1.7 Growth doubles, guards against overflow, and never returns less than requested

**Scope:** everywhere · **From:** P3 · **Checked by:** review, test · **Class:** defect

**Finding:** Doubling without an `int` overflow guard, or a growth method that returns less capacity than requested without failing.

`checkCapacity(n)` doubles with a floor at the request and fails above `MAX_ARRAY_SIZE = Integer.MAX_VALUE - 8`, a
soft maximum like the JDK's `ArraysSupport.SOFT_MAX_ARRAY_LENGTH`: below the VM limits likely to be met, not
guaranteed. `setPos(n)` pre-sizes for index writes; its javadoc says it reveals stale slots. The sparse write
`extendAndSet(i, v)` checks `i` before `checkCapacity(i + 1)`.

```java
// don't: a request above the cap gets a smaller array and no error
final long doubled = Math.max((long) len << 1, capacity);
data = Arrays.copyOf(data, (int) Math.min(doubled, Integer.MAX_VALUE - 8));
// do
if (capacity < 0 || capacity > MAX_ARRAY_SIZE) {
    throw new IllegalArgumentException("capacity out of range [capacity=" + capacity
            + ", max=" + MAX_ARRAY_SIZE + "]");
}
final long doubled = Math.max((long) len << 1, capacity);
data = Arrays.copyOf(data, (int) Math.min(doubled, MAX_ARRAY_SIZE));
```

### G-1.8 Flat records in primitive lists with slot-offset constants

**Scope:** hot path · **From:** P3 · **Checked by:** review, measure · **Class:** rule

**Finding:** A list of small records or objects, one per row, on a hot path whose measured allocation shows it, where a strided primitive list would do.

One `LongList` with a power-of-two stride and named offsets instead of an object per row. Packed handles
(`(hi << 44) | lo`) and packed type tags (`type & 0xFF`, flags in the upper bits) follow the same idea.

```java
// don't: an object per block
record Block(long startNanos, long endNanos, int kind, long monitorId) {}
final List<Block> blocks = new ArrayList<>();
// do: 4 longs per block
static final int SLOT_SIZE = 4;                            // power of two
static final int OFF_START = 0;
static final int OFF_END = 1;
final long startNanos = blocks.getQuick(i * SLOT_SIZE + OFF_START);
```

### G-1.9 Static lookup tables indexed by tag, not maps or enum switches

**Scope:** hot path · **From:** P3 · **Checked by:** review · **Class:** rule

**Finding:** A map, or a `switch` whose every arm only yields a constant, over a dense ordered tag range on a hot path, where a static array would be one load.

A `static final` array filled in a `static {}` block. The tag definitions state the invariant (dense, ordered,
`COUNT` last) in a comment; the table depends on it.

```java
// don't: a switch whose every arm yields a constant
static String nameOf(final int kind) {
    return switch (kind) {
        case THREAD_PARK -> "jdk.ThreadPark";
        case JAVA_MONITOR_WAIT -> "jdk.JavaMonitorWait";
        default -> throw new IllegalArgumentException("unknown kind [kind=" + kind + "]");
    };
}
// do: one load
private static final String[] NAMES = new String[COUNT];   // indexed by tag: dense, ordered, COUNT last
static {
    NAMES[THREAD_PARK] = "jdk.ThreadPark";
    NAMES[JAVA_MONITOR_WAIT] = "jdk.JavaMonitorWait";
}
```

### G-1.10 An `int` tag where a value is persisted or sent, or switched on a hot path where the dispatch shows in a profile (G-16.1); an enum otherwise

**Scope:** hot path · **From:** P1, P3 · **Checked by:** review · **Class:** rule

**Finding:** An `int` tag with no `nameOf`, or booleans that together encode a kind. (An enum persisted or sent by ordinal is G-15.11.)

An enum where the value stays in memory and carries behaviour or a label. Tags are chained (`B = A + 1`) and have
`nameOf(int)`. Booleans that together encode a kind become one tag or enum, so an object cannot lose its kind. Switch
with arrows; a dense `int` range compiles to a jump table (`tableswitch`).

```java
// don't: two booleans encode three kinds, and the fourth combination means nothing
private boolean isPark;
private boolean isWait;
// do
public static final int THREAD_PARK = JAVA_MONITOR_ENTER + 1;
public static final int JAVA_MONITOR_WAIT = THREAD_PARK + 1;
public static final int COUNT = JAVA_MONITOR_WAIT + 1;
public static String nameOf(final int kind) { return NAMES[kind]; }
```

### G-1.11 A `keyIndex` result is used only until the next mutation

**Scope:** everywhere · **From:** P3 · **Checked by:** review, test · **Class:** defect

**Finding:** A `keyIndex` (or slot) result used after any insert, remove or rehash of the same map.

An insert can rehash and a backward-shift delete moves keys, so the slot may then hold another key or none.

```java
// don't: the put in between may rehash, so i names another slot
final int i = map.keyIndex(a);
map.put(b, valueB);
map.putAt(i, a, valueA);
// do: take the index after the last mutation
map.put(b, valueB);
final int i = map.keyIndex(a);
if (i >= 0) { map.putAt(i, a, valueA); }
```

### G-1.12 A narrowing conversion that can leave the target range is checked or clamped

**Scope:** everywhere · **From:** P3 · **Checked by:** review, test · **Class:** defect

**Finding:** A narrowing primitive conversion (`(int)` of a `long`, `(int) Math.round(double)`, `(short)`, `(char)` or `(byte)` of an `int`) of a value that can exceed the target range, with no check or clamp before it.

An integer narrowing keeps the low bits, so an out-of-range value wraps, often to the other sign. `Math.toIntExact`
where an out-of-range value is an error; `Math.clamp` where saturating is the right answer.

```java
// don't: past 2^31 pixels the long wraps, and a point far above the view is drawn below it
return (int) Math.round(ratio * span);
// do: far outside the screen, still inside int range
return Math.clamp(Math.round(ratio * span), -FAR_PIXELS, FAR_PIXELS);
```

---

## 2. Text and formatting

*Scope:* hot path. Final reporting (text, HTML or JSON written once at the end) is exempt, as G-2.3 says.

### G-2.1 `CharSequence` at API boundaries; `String` only for identity or storage

**Scope:** hot path · **From:** P3 · **Checked by:** review · **Class:** rule

**Finding:** A `String` created on a hot path to pass text between components that could take a `CharSequence` window, a stored `CharSequence` that is not copied and not named `...WithBorrowed`, or a `CharSequence` implementation that breaks the interface's contract (an unchecked index, a `subSequence` that throws, a `toString()` that does not return exactly its characters).

A tokenizer hands out a reusable window over its input, re-pointed with `of(base, lo, hi)`; a consumer that keeps a
token takes a snapshot, and copies only to assemble one from parts. `charAt` checks with `Objects.checkIndex` (three
compares, inlined by the JIT), and `subSequence` returns a new window. A collection that stores a `CharSequence`
copies it, unless the method is named `...WithBorrowed` and the caller guarantees lifetime and immutability.

```java
// don't: a String per token
consumer.accept(line.substring(lo, hi));
// do: the same window, re-pointed
consumer.accept(window.of(line, lo, hi));
```

### G-2.2 Keyword and name matching allocates nothing

**Scope:** hot path · **From:** P3 · **Checked by:** review · **Class:** rule

**Finding:** `toLowerCase`, `toUpperCase` or `subSequence` used to match names or keywords on a hot path, `equalsIgnoreCase` that forces a `toString()` of a `CharSequence`, or a `| 32` comparison against an expected character that is not a letter.

Length first, then char by char. ASCII case folding with `| 32` applies only where the expected character is a letter,
since it maps others onto different ones (`'['` onto `'{'`). `equalsIgnoreCase` only between two `String`s. Every
comparison and parse helper has a `(seq, lo, hi)` overload, and lookup maps hash the raw `CharSequence` with
`keyIndex(seq, lo, hi)`. Resolving each name to an `int` tag once and switching on the tag also allocates nothing.

```java
// don't: two Strings per comparison
return tok.toString().toLowerCase(Locale.ROOT).equals(lower);
// do: lower holds lower-case ASCII
if (tok.length() != lower.length()) { return false; }
for (int i = 0, n = lower.length(); i < n; i++) {
    final char e = lower.charAt(i);
    final char c = e >= 'a' && e <= 'z' ? (char) (tok.charAt(i) | 32) : tok.charAt(i);
    if (c != e) { return false; }
}
return true;
```

### G-2.3 Numbers are formatted and parsed by hand into sinks

**Scope:** hot path · **From:** P3 · **Checked by:** review · **Class:** rule

**Finding:** Any conversion of a number to a new `String` on a hot path outside final reporting: `toString`, `valueOf`, concatenation, `format` or `formatted`, `StringBuilder.toString`, `DecimalFormat`, `MessageFormat`.

`append(sink, int)` writes the digits in place and prints the sentinel as `null`; `parseInt(cs, lo, hi)` throws the
reusable numeric exception (G-5.1), `parseIntQuiet` returns the sentinel. `StringBuilder.append(int|long|double)`
writes the digits in place and counts as a sink; its `toString()` does not.

```java
// don't: a String per number
sink.put(Long.toString(durationNanos));
// do
sink.put(durationNanos);
```

### G-2.4 A sink protocol is the printing contract; `toString()` is debug-only

**Scope:** hot path · **From:** P1, P3 · **Checked by:** review · **Class:** rule

**Finding:** A type that appears in reports or logs on a hot path and is printed through `toString()` or string concatenation instead of `toSink`.

A self-typed fluent `CharSink<T>` returns `this` from every `put`; `putAscii` skips encoding when the caller knows the
text is ASCII. Whatever appears in a report, a log line or an error implements `toSink(CharSink)`; its `toString()`
delegates to a thread-local sink and caps the output, so a debugger does not hang on a large structure. A type that
implements `CharSequence` returns exactly its characters from `toString()` (G-2.1); the capped, debug-only
`toString()` applies to other types. The thread-local sink is cleared on every acquisition: never hold it across a
call that may acquire it too.

```java
// don't: a String per printed row
@Override
public String toString() { return "Block[start=" + startNanos + ", end=" + endNanos + "]"; }
// do
@Override
public void toSink(final CharSink<?> sink) {
    sink.putAscii("Block[start=").put(startNanos).putAscii(", end=").put(endNanos).put(']');
}
```

### G-2.5 Under `-ea`, a pool may hand out a fresh instance with a stack trace; its tests also run with `-da`

**Scope:** hot path · **From:** P1 · **Checked by:** review, test · **Class:** rule

**Finding:** An `assert (x = …) != null` that swaps a pooled or reusable object under `-ea`, in a pool whose tests never also run with assertions disabled for its class (`-da:<class>`).

Assertions are on in tests and off in production, so an assignment inside an `assert` lets the test build capture a
stack trace that production skips. Capture is decided in the constructor (`writableStackTrace`); overriding
`getStackTrace()` is no way to hide a trace, since loggers that render through it (Logback's `ThrowableProxy`) print
what it returns.

```java
public static ParseException at(final int position) {
    ParseException ex = tlParseException.get();                // the pooled instance, no stack trace
    assert (ex = new ParseException(true)) != null;            // under -ea: a fresh instance with a trace
    ex.reset(position);
    return ex;
}
```

The swap means the test build no longer exercises the reuse production depends on: a message read after the next
`at(...)` on the same thread is intact in tests and overwritten in production (G-5.1). Run the pool's own tests a
second time with `-da:<class>`.

---

## 3. Object lifecycle and reuse

*Scope:* hot path, except G-3.3, G-3.4 and G-3.5, which bind everywhere: any code that uses a pool, a flyweight record
or a capability flag.

### G-3.1 Allocate once, re-point with `of(...)`

**Scope:** hot path · **From:** P3 · **Checked by:** review, measure · **Class:** rule

**Finding:** A heavy object or cursor constructed per call on a hot path where re-pointing one instance with `of(...)` would do.

Heavy objects expose `of(...)`, `init(...)` or `reopen()`, which reset state and return `this`; the constructor runs
once. A factory of cursors or iterators hands out the same instance each call and documents that callers must not
hold one across calls.

```java
// don't
public Cursor cursor(final Source src) { return new Cursor(src); }
// do: the same field every call
public Cursor cursor(final Source src) { return cursor.of(src); }
```

### G-3.2 `Mutable.clear()` resets logical state; `close()` releases resources

**Scope:** hot path · **From:** P1, P5 · **Checked by:** review, test · **Class:** rule

**Finding:** A `clear()` that leaves part of the object's logical state unreset (capacity, configuration and injected collaborators are kept), or a new field not added to `clear()` and the copy methods.

`clear()` resets every field of logical state; a comment on the field block reminds maintainers to extend `clear()`
and any copy method when they add one. A `QuietCloseable` narrows `close()` to throw no `IOException`, so cleanup
chains need no `try`/`catch`.

```java
// don't: free and the no-entry-key flag survive clear()
@Override
public void clear() { Arrays.fill(keys, noEntryKey); Arrays.fill(values, null); size = 0; }
// do
@Override
public void clear() {
    Arrays.fill(keys, noEntryKey); Arrays.fill(values, null);
    free = capacity; size = 0; hasNoEntryKey = false;
}
```

### G-3.3 Pooled objects come from an `ObjectPool` that clears each object it hands out

**Scope:** everywhere · **From:** P3 · **Checked by:** review, test · **Class:** defect

**Finding:** A pooled object handed out without `clear()`, released twice, or kept after the pool was cleared.

`next()` clears the object it hands out; `pool.clear()` releases all of them in O(1). Releasing one is O(n) and kept
for exceptional cases. A parser owns one pool per node type and `parse()` starts by clearing them all. Thread-local
scratch has the same shape: a `ThreadLocal<StringSink>` built with `StringSink::new`, and `acquire()` / `release()`
paired in `finally` where re-entry is possible.

```java
// don't: the object comes back with the last user's state
public T next() {
    if (pos == list.size()) { list.add(factory.get()); }
    return list.getQuick(pos++);
}
// do
public T next() {
    if (pos == list.size()) { list.add(factory.get()); }
    final T o = list.getQuick(pos++);
    o.clear();
    return o;
}
```

### G-3.4 Flyweight records: a moving window, not a value

**Scope:** everywhere · **From:** P1 · **Checked by:** review, test · **Class:** defect

**Finding:** A value obtained from a flyweight record kept past the next `hasNext()` without a copy.

One record instance serves every row; `hasNext()` tests and advances; `toTop()` is cheap and keeps cached state.
Nothing obtained from the record, a `CharSequence` included, survives the next `hasNext()` unless copied into a sink.
To compare two values of the same record, use A/B accessor pairs with one flyweight per column, so reading column 2
does not invalidate column 1.

```java
// don't: first points at the current row's text once hasNext() moves on
final CharSequence first = cursor.hasNext() ? record.getStr(0) : null;
while (cursor.hasNext()) { compare(first, record.getStr(0)); }
// do: copy what outlives the row
final StringSink first = new StringSink();
if (cursor.hasNext()) { first.put(record.getStr(0)); }
while (cursor.hasNext()) { compare(first, record.getStr(0)); }
```

### G-3.5 Factories are reusable, cursors are per execution, and capability flags default to the safe answer

**Scope:** everywhere · **From:** P1, P3 · **Checked by:** review · **Class:** rule

**Finding:** A capability flag whose default is unsafe for the question it answers, or one property used for both optimisation safety and semantic legality.

A factory is built once and executed many times; reusing its cursors on a hot path is G-3.1. Capability flags are
boolean `default` methods, and each default is correct for every implementation (G-10.6). A flag consulted for
optimisation safety defaults to "unsafe to optimise"; a flag consulted for semantic legality defaults to permissive.
The two have opposite safe defaults, so they never share one property.

```java
// don't: an implementation that forgets to override it is optimised wrongly
default boolean supportsRandomAccess() { return true; }
// do: the unsafe-to-optimise answer
default boolean supportsRandomAccess() { return false; }
```

### G-3.6 Mark non-retained parameters with `@NotRetained`

**Scope:** hot path · **From:** P1 · **Checked by:** review · **Class:** defect

**Finding:** A callee that keeps a parameter marked `@NotRetained`, or a caller that reuses a flyweight (a view re-pointed with `of(...)`, G-3.1) after passing it to a method that keeps it.

`@NotRetained` is a source-retention annotation of the project's own, `@Target(ElementType.PARAMETER)`: the method
does not keep a reference, and the caller may reuse the argument at once. A project method whose flyweight parameter
lacks it keeps the reference, and the caller passes an owned copy; so does a library method whose documentation says
it keeps the reference. (`java.beans.Transient` is a different, method-only annotation; the name avoids it.)

```java
// don't: keeps a window the caller re-points
void addFrame(@NotRetained final CharSequence className, final int line) { frames.add(className); }
// do: copies it
void addFrame(@NotRetained final CharSequence className, final int line) { frames.add(className.toString()); }
```

### G-3.7 A null object instead of a null reference on data paths

**Scope:** hot path · **From:** P3 · **Checked by:** review, measure · **Class:** rule

**Finding:** A `null` check in a per-row or per-event loop that a profile shows, where a null object would remove it and the call site stays mono- or bimorphic.

A `NullSource.INSTANCE` answers every read with the type's sentinel; column or slot arrays are pre-filled with it; a
`NOOP_ROW` stands for a `null` row and a `NullLogRecord.INSTANCE` for a full log queue. A third implementation at the
call site makes the call megamorphic and can cost more than the test it removed.

```java
// don't
for (int i = 0; i < n; i++) { total += sources[i] == null ? 0 : sources[i].getLong(row); }
// do: empty slots hold NullSource.INSTANCE, which answers 0
for (int i = 0; i < n; i++) { total += sources[i].getLong(row); }
```

---

## 4. Resource ownership and cleanup

*Scope:* everywhere; G-4.7 *skip unless* the code uses native memory.

### G-4.1 Every `close()` is idempotent and safe on a half-built object

**Scope:** everywhere · **From:** P5 · **Checked by:** review, test · **Class:** defect

**Finding:** A `close()` that is not idempotent, throws on a half-built object, or sets its closed flag after the real close.

Key it on an is-open sentinel (`handle != 0`, `buffer != null`) or on a flag flipped before the real close: plain
on one thread, atomic where two threads can close.

```java
// don't: a throwing doClose() runs again on the next close()
@Override
public void close() {
    if (!closed) {
        doClose();
        closed = true;
    }
}

// do: flip first, atomically where the exit path and a shutdown hook can both close
@Override
public void close() {
    if (closed.compareAndSet(false, true)) {
        doClose();
    }
}
```

### G-4.2 Constructors and factories that acquire resources roll back on failure

**Scope:** everywhere · **From:** P5 · **Checked by:** review, test · **Class:** defect

**Finding:** A constructor or factory method that acquires a resource and leaks it when a later step throws.

Assign non-owning fields before the `try` and owning ones inside it; on any throwable, close them through a method
no subclass overrides (G-9.5), keep the primary (G-4.3) and rethrow it.

```java
// don't: an OutOfMemoryError from allocate() leaks the open channel
Window(final Path file, final int windowBytes) throws IOException {
    channel = FileChannel.open(file);
    buffer = ByteBuffer.allocate(windowBytes);
}

// do
Window(final Path file, final int windowBytes) throws IOException {
    channel = FileChannel.open(file);
    try {
        buffer = ByteBuffer.allocate(windowBytes);
    } catch (final Throwable t) {
        try { channel.close(); } catch (final IOException e) { t.addSuppressed(e); }
        throw t;
    }
}
```

### G-4.3 Cleanup attempts every resource and drops no failure

**Scope:** everywhere · **From:** P1, P5 · **Checked by:** review · **Class:** defect

**Finding:** A multi-resource cleanup that stops at the first failure, a cleanup failure dropped, or a writer whose close failure on the success path does not reach the data's owner as an `IOException`.

Where the module has a `free` helper, cleanup uses it (G-4.8); without one, a null-guarded close is allowed only for a
single resource whose failure the caller handles. A best-effort cleanup threads a failure chain, so every resource is
attempted and later failures are suppressed into the first:

```java
// don't: the first close() that throws leaves the rest open
for (final Closeable c : resources) {
    c.close();
}

// do
public static <T extends Closeable> T free(final T o) {
    if (o != null) {
        try { o.close(); } catch (final IOException e) { throw new FatalError(e); }
    }
    return null;
}

public static Throwable freeBestEffort(final Throwable primary, final Closeable o) {
    try {
        free(o);
    } catch (final Throwable t) {
        if (primary == null || t == primary) {
            return t;   // a reusable exception thrown again: addSuppressed(itself) would throw
        }
        if (!(t instanceof Error)) {
            primary.addSuppressed(t);
            if (primary.getSuppressed().length > 0) {
                return primary;
            }
        }
        t.addSuppressed(primary);   // an Error wins, and so does any failure a primary that suppresses none drops
        return t;
    }
    return primary;
}
```

A failure in `close()` of a reader or a native handle becomes an `Error` (`free`). A writer's data is complete only if
its `close()` succeeds: on the success path the close is the last step of the `try` (or try-with-resources ends
normally), so its `IOException` reaches the data's owner; on a failure path the body's exception stays primary and
the close failure is suppressed into it.

### G-4.4 Detach, then free

**Scope:** everywhere · **From:** P5 · **Checked by:** review · **Class:** defect

**Finding:** A close that can free a resource twice.

One thread: null or zero each field before freeing what it held. Several threads: `final` fields behind an atomic
closed flag (G-4.1).

```java
// don't: a close() re-entered from a child's close frees cursor and filter again
private void doClose() {
    rethrow(freeBestEffort(freeBestEffort(null, cursor), filter));
}

// do: one thread
private void doClose() {
    final Cursor c = cursor;
    cursor = null;
    final Filter f = filter;
    filter = null;
    rethrow(freeBestEffort(freeBestEffort(null, c), f));
}
```

### G-4.5 Ownership is a tree

**Scope:** everywhere · **From:** P5 · **Checked by:** review · **Class:** defect

**Finding:** An owner that does not close what it built on a failure, or a child closed by two owners.

Composites forward `init`, `close` and `toTop` to children through interface `default` methods; leaves do nothing.
Whoever builds a partial tree tears it down on failure; a builder that replaces a subtree closes the subtree it
dropped.

```java
// don't: the constant replaces both children and nobody closes them
if (left.isConstant() && right.isConstant()) {
    return Constant.of(left.getLong() + right.getLong());
}

// do
if (left.isConstant() && right.isConstant()) {
    final long sum = left.getLong() + right.getLong();
    rethrow(freeBestEffort(freeBestEffort(null, left), right));   // a failing left still closes right
    return Constant.of(sum);
}
```

### G-4.6 An `Error` poisons an object; a `RuntimeException` leaves it usable

**Scope:** everywhere · **From:** P5 · **Checked by:** review, test · **Class:** defect

**Finding:** An object that stays usable after an `Error` left it half-written.

After a `RuntimeException` the object is still usable. After an `Error`, or a failure that leaves its data
half-written (an open row, a failed rollback), it is poisoned: it refuses further use until it is closed and reopened.

```java
// don't: the next append writes after a half-written row
void append(final Row row) {
    try {
        writeRow(row);
    } catch (final Error e) {
        LOG.log(Level.ERROR, "could not append row, carrying on [table=" + table + ']', e);
    }
}

// do
void append(final Row row) {
    checkNotPoisoned();   // throws once poisoned: the writer is closed and reopened
    try {
        writeRow(row);
    } catch (final Error e) {
        poisoned = e;
        throw e;
    }
}
```

### G-4.7 Native memory has an owner, a tag and a size

**Scope:** skip unless native memory · **From:** P5 · **Checked by:** review, test · **Class:** defect

**Finding:** Native memory allocated per operation that is freed by the GC (`Arena.ofAuto()`, a direct or mapped `ByteBuffer`) rather than by a confined arena, native memory from a native allocator or `Unsafe` outside an `Arena`, an arena without a tag or byte count, an address cached across a reallocation, or a length read from a file dereferenced before a range check.

Native memory comes from an `Arena` (G-16.9): a confined one per owner, or a shared one that lives as long as its
owner, closed per G-4.5. Memory the GC frees (`Arena.ofAuto()`, direct and mapped `ByteBuffer`s) serves only
long-lived buffers allocated at setup. Each arena carries a tag and counts its bytes, so a leak report names the
subsystem. Fixed-width reads may be assert-guarded; a length read from a file is range-checked before dereference,
because an out-of-bounds native read crashes the process.

```java
// don't: per read, released when a collection runs
final ByteBuffer page = ByteBuffer.allocateDirect(pageSize);

// do: per read, released when the read ends; the tag names the subsystem, the arena counts its bytes
try (final Arena arena = Arenas.confined(MemoryTag.READ)) {
    final MemorySegment page = arena.allocate(pageSize);
    read(page);
}
```

### G-4.8 Cleanup goes through the module's `free` helper

**Scope:** everywhere · **From:** P1, P5 · **Checked by:** review · **Class:** rule

**Finding:** A null-guarded `close()` written inline (in any form: `if (x != null)`, `Optional.ofNullable(x).ifPresent(...)`, `Objects.nonNull`) where the module has a `free` helper for that kind of resource.

One idiom per concept (G-13.2): `x = free(x)` closes, nulls and handles the failure the module's way.

```java
// don't
if (reader != null) {
    reader.close();
    reader = null;
}

// do
reader = free(reader);
```

### G-4.9 A thread owner that dies says so and refuses work

**Scope:** everywhere · **From:** P5, P6 · **Checked by:** review, test · **Class:** defect

**Finding:** An object that owns a loop thread (event loop, watchdog, single-writer loop) and keeps accepting work after an `Error` ended that thread, or a loop thread that ends on a throwable without logging it.

The loop catches the `Error` around each unit of work, records it where the owner's submit methods read it, logs it
with its stack and ends. From then on the owner refuses work: it throws, or drops the work and reports once.

```java
// don't: an Error ends the thread; dispatch() keeps queueing intents nobody applies
while (running) {
    apply(queue.take());
}

// do
try {
    apply(intent);
} catch (final RuntimeException e) {   // the intent failed; the reducer stays usable (G-4.6)
    failedIntents.increment();           // counted; a service rate-limits the line below (G-14.7)
    LOG.log(Level.WARNING, "intent failed [intent=" + intent.getClass().getSimpleName() + ']', e);
} catch (final Error e) {
    failure = e;   // volatile: dispatch() reads it on the callers' threads and drops intents from now on
    LOG.log(Level.ERROR, "the reducer stopped on an error [intent=" + intent.getClass().getSimpleName() + ']', e);
    return;
}
```

---

## 5. Errors

*Scope:* everywhere, except G-5.1 and G-5.2, which are hot path.

### G-5.1 Exceptions are reusable, message-building and stack-trace-free

**Scope:** hot path · **From:** P3 · **Checked by:** review, measure · **Class:** rule

**Finding:** A new exception with a stack trace created per event on a hot path, a reusable exception's message read after the next call to its factory on the same thread, or a reusable exception whose `getMessage()` does not return the message it built.

One instance per thread from a `ThreadLocal`; its factory (`at(...)`) clears the owned sink; the message is built with
`put(...)` overloads for `CharSequence`, `char`, `int`, `long`, `double` and `Sinkable`, never `Object` or
`String.format`. The constructor captures a stack trace only under `-ea` (G-2.5). A pure control-flow signal is a
`static final INSTANCE` with a private constructor.

```java
// don't: a stack trace and a String per bad token
throw new ParseException("unexpected token [position=" + position + ']');

// do
public final class ParseException extends RuntimeException implements Sinkable {
    @Serial
    private static final long serialVersionUID = 1L;
    private static final ThreadLocal<ParseException> tlParseException =
            ThreadLocal.withInitial(() -> new ParseException(false));
    private final transient StringSink message = new StringSink();
    private int position;

    private ParseException(final boolean trace) {
        super(null, null, false, trace);       // no suppression; a stack trace only when asked (G-2.5)
    }

    public static ParseException at(final int position) {
        ParseException ex = tlParseException.get();
        assert (ex = new ParseException(true)) != null;
        ex.reset(position);
        return ex;
    }

    public ParseException put(final CharSequence cs) { message.put(cs); return this; }
    public ParseException put(final long v)    { message.put(v);  return this; }
    public CharSequence getFlyweightMessage()  { return message; }
    @Override public String getMessage()       { return message + " [position=" + position + ']'; }   // allocates
    @Override public void toSink(final CharSink<?> s) { s.put(message).put(" [position=").put(position).put(']'); }

    private void reset(final int position) {
        message.clear();
        this.position = position;
    }
}

public final class BufferFull extends Exception {
    public static final BufferFull INSTANCE = new BufferFull();
    @Serial
    private static final long serialVersionUID = 1L;
    private BufferFull() { super(null, null, false, false); }
}
```

A message read from a reusable exception is invalid after the next call to its factory on that thread: copy or log it
first. `getMessage()` snapshots the sink, so a generic logger or an uncaught-exception handler shows the text; it
allocates and is called only on diagnostic paths. A factory that sets extra state on the shared instance resets it at
the write site; a reader of optional state gates on a discriminator (an error code). A reusable exception carries no
suppressed exception (G-4.3). On virtual threads a thread-local exception is created once per task (G-16.4): pass one
explicitly or keep that code on platform threads. `new IllegalArgumentException(...)` at setup is not a finding.

### G-5.2 Named static factories, not constructors

**Scope:** hot path · **From:** P1 · **Checked by:** review · **Class:** rule

**Finding:** A hot-path exception built by a constructor where a named factory sets its flags. (Code that derives meaning from message text is G-5.7.)

The factory names the case (`ParseException.unexpectedToken(pos, tok)`, `Failure.critical(errno)`,
`Failure.nonCritical()`) and sets the flags (`isInterruption()`, `isCritical()`) with the message.

```java
// don't: whether the failure is critical is left to the reader of the text
throw new Failure("could not open, critical [file=" + path + ", errno=" + errno + ']');

// do
throw Failure.critical(errno).put("could not open [file=").put(path).put(']');
```

### G-5.3 Message shape is `verb phrase [key=value, key=value]`, ASCII only

**Scope:** everywhere · **From:** P1, P6 · **Checked by:** review · **Class:** rule

**Finding:** An error or log message that omits a value needed to act on it (the offending value, the limit, the identifier), that carries such values other than as `key=value` inside `[...]` after the text, or that contains non-ASCII characters. A message with no values to carry (`gap must be positive`) is not a finding. Text written for a user or an agent (a notice, a tool error) follows the UI's language and is not covered.

```java
// don't
throw new IOException("Could not open " + path + " (errno " + errno + ")");

// do
throw Failure.critical(errno).put("could not open [file=").put(path).put(", errno=").put(errno).put(']');
```

An error position points at the offending token, or at the end when input ran out.

### G-5.4 One checked exception per subsystem boundary; everything else unchecked

**Scope:** everywhere · **From:** P1, P5 · **Checked by:** review · **Class:** rule

**Finding:** A public method of a type the Apply section names as a subsystem entry point that declares more than one checked exception type, or that lets a checked exception of another subsystem escape untranslated. `InterruptedException` and the park signals of G-8.2 do not count.

The checked exception walks from the parser to the entry point, so every layer propagates or translates it. An
unchecked one is caught at the call site and converted into that layer's domain error.

```java
// don't: the store's IOException escapes the SQL entry point
public Table open(final CharSequence name) throws SqlException, IOException {
    return store.open(name);
}

// do
public Table open(final CharSequence name) throws SqlException {
    try {
        return store.open(name);
    } catch (final IOException e) {
        throw SqlException.of(e).put("could not open table [table=").put(name).put(']');
    }
}
```

### G-5.5 `assert` for internal invariants; explicit throw for external input

**Scope:** everywhere · **From:** P3 · **Checked by:** review, test · **Class:** defect

**Finding:** An `assert` guarding file-, user- or peer-controlled input. (A run-time check of an internal invariant on a hot path is G-1.6.)

Asserts document buffer-pointer arithmetic, state-machine preconditions and impossible branches. Disabled, they cost
only bytecode: they stay out of accessors that must inline from cold call sites (35 bytes), or the cost is measured
(G-13.10); a `Quick` method keeps its one precondition assert (G-1.6). A `PARANOIA` flag gates expensive checks
that some test runs enable.

```java
// don't: under -da a corrupt length reads past the page
final int len = page.getInt(offset);
assert len >= 0 && len <= MAX_ROW_BYTES;

// do
final int len = page.getInt(offset);
if (len < 0 || len > MAX_ROW_BYTES) {
    throw new CorruptFileException("row length out of range [len=" + len + ", max=" + MAX_ROW_BYTES + ']');
}
```

### G-5.6 Capture the cause before cleanup

**Scope:** everywhere · **From:** P3 · **Checked by:** review · **Class:** defect

**Finding:** Cleanup run before the original error or `errno` was captured.

Read `errno` (or the original exception) first, then close, then throw; a cleanup call may overwrite it.

```java
// don't: close() may overwrite errno
ff.close(fd);
throw Failure.critical(ff.errno()).put("could not read [file=").put(path).put(']');

// do
final int errno = ff.errno();
ff.close(fd);
throw Failure.critical(errno).put("could not read [file=").put(path).put(']');
```

### G-5.7 Code never derives meaning from an exception's message text

**Scope:** everywhere · **From:** P1, P3 · **Checked by:** review · **Class:** defect

**Finding:** A branch, retry decision, status code or test assertion that reads `getMessage()` (or `toString()` of an exception), or the human-readable text a child process or remote peer writes (stderr, an error string), to decide what happened. A test that asserts a text the method's documentation says is shown to a user or an agent verbatim is not a finding.

Meaning travels in the type, an error code or a factory flag (G-5.2); from a child or a peer, in its exit code or a
machine field. Text that must be read is produced under `LC_ALL=C`.

```java
// don't
if (e.getMessage().contains("timed out")) {
    retry();
}

// do
if (e instanceof SocketTimeoutException) {
    retry();
}
```

---

## 6. Logging

*Scope:* G-6.1 to G-6.4 *skip unless* hot-path logger: the Apply section names an asynchronous,
lossy logger of the repository's own, whose class names replace `Log` and `LogFactory` below.
Without one, a hot path logs only through counters and the aggregation of G-14.7, never per
event. G-6.5 everywhere except hot path.

### G-6.1 A fluent chain terminated by `$()`; the record is a reserved slot

**Scope:** skip unless hot-path logger · **From:** P3 · **Checked by:** review, test · **Class:** defect

**Finding:** String concatenation or boxing inside a hot-path log call, or a log chain not terminated.

Typed `$(int|long|double|boolean|char|CharSequence|Throwable)` overloads write straight into the record's buffer.
`$()` ends the line and commits; an unterminated chain leaks the slot, and the logger detects and reports it.

```java
// don't: a String per event
LOG.info().$("stall detected [thread=" + threadName + ", gapMs=" + gapMs + ']').$();

// do
LOG.info().$("stall detected [thread=").$(threadName).$(", gapMs=").$(gapMs).$(']').$();
```

### G-6.2 Plain `$(CharSequence)` is ASCII-only; `$safe()` for untrusted text

**Scope:** skip unless hot-path logger · **From:** P3 · **Checked by:** review · **Class:** rule

**Finding:** Untrusted text (file, wire, exception message) written without encoding on the hot-path logger.

A reusable exception is logged as `$safe(e.getFlyweightMessage())`; a foreign throwable as `$(e)`, which prints its
trace into the same record.

```java
// don't: a path from the wire may carry control characters
LOG.error().$("could not open [file=").$(path).$(']').$();

// do
LOG.error().$("could not open [file=").$safe(path).$(']').$();
```

### G-6.3 Default logging is lossy; waiting variants are opt-in

**Scope:** skip unless hot-path logger · **From:** P3, P6 · **Checked by:** review · **Class:** rule

**Finding:** A waiting log call on a path where losing the line is acceptable, or a lossy one where it is not.

When the queue is full a lossy chain is a no-op (a shared `NullLogRecord`). `errorW()` and `infoW()` wait for a slot
and are used only where losing the line is worse than stalling the caller; their values are computed before the chain
starts, so an exception cannot leak the slot. `critical()` always waits. `isEnabled()` guards only expensive
formatting done outside the chain.

```java
// don't: a per-row notice stalls the writer when the queue is full
LOG.infoW().$("row skipped [table=").$(table).$(']').$();

// do: the notice may be lost; the line that says commits are in doubt may not
LOG.info().$("row skipped [table=").$(table).$(']').$();
LOG.errorW().$("commit failed, commits in doubt [table=").$(table).$(", fromTxn=").$(fromTxn).$(']').$();
```

### G-6.4 One `private static final` hot-path logger per class

**Scope:** skip unless hot-path logger · **From:** P1 · **Checked by:** review · **Class:** rule

**Finding:** More than one logger per class, or a logger that is not `private static final`.

`Log` and `LogFactory` are the repository's hot-path logger, not Apache Commons Logging. A logger named after its
class keeps routing and filtering by class working; `static final` lets the JIT fold the level check.

```java
// don't
private final Log log = LogFactory.getLog(getClass());

// do
private static final Log LOG = LogFactory.getLog(TableWriter.class);
```

### G-6.5 Off the hot path: `System.Logger`, one per class, messages shaped as G-5.3

**Scope:** everywhere except hot path · **From:** P1, P6 · **Checked by:** review · **Class:** rule

**Finding:** A logger other than `System.Logger` off the hot path, an exception that ends the operation the caller asked for logged without its stack, or an exception the code expected and handled with a defined fallback logged with its stack.

`private static final System.Logger LOG = System.getLogger(X.class.getName());`. A handled exception goes into the
brackets as `cause=` with its class and message (`toString()`).

```java
// don't: the fallback prints a stack; the failed start prints none
LOG.log(Level.WARNING, "cannot read the settings file, defaults used [file=" + file + ']', e);
LOG.log(Level.WARNING, "cannot start the database [folder=" + folder + ", cause=" + e + ']');

// do
LOG.log(Level.WARNING, "cannot read the settings file, defaults used [file=" + file + ", cause=" + e + ']');
LOG.log(Level.WARNING, "cannot start the database [folder=" + folder + ']', e);
```

---

## 7. Concurrency

*Scope:* G-7.1 to G-7.5 and G-7.9 *skip unless* worker pool; G-7.8 hot path; the others everywhere.

### G-7.1 A ring-queue claim is paired with `done()` in `finally`, and each sequence matches its owners

**Scope:** skip unless worker pool · **From:** P3 · **Checked by:** review, test · **Class:** defect

**Finding:** A `next()` claim not paired with `done()` in a `finally`, a producer spinning on a full queue, or a single-owner sequence used by two threads.

Slots are pre-allocated from a factory, capacity is a power of two, `get(cursor)` is `buf[(int) (cursor & mask)]`.
`next()` returns a cursor, `-1` when nothing is available, `-2` after a lost race. Producers do not spin on `-1`:
they do the work inline, retry a bounded number of times, or use a blocking claim when the message must not drop.
Single-producer and single-consumer sequences have no CAS and are unsafe with two callers; multi-owner sequences
stamp a per-slot lap flag because claims complete out of order. Wire barriers (`pub.then(sub).then(pub)`) before
any `next()`; a fan-out barrier's available index is the minimum across subscribers.

```java
// don't: a throwing process() keeps the slot claimed forever
final long c = seq.next();
if (c > -1) {
    process(queue.get(c));
    seq.done(c);
}
// do
final long c = seq.next();
if (c > -1) {
    try {
        process(queue.get(c));
    } finally {
        seq.done(c);
    }
}
```

### G-7.2 Publish with a release store, read with an acquire load; CAS through a `VarHandle` on a `volatile` field

**Scope:** skip unless worker pool · **From:** P3 · **Checked by:** review · **Class:** defect

**Finding:** A single-writer data-path field (sequence, cursor, position) held in an `Atomic*` object, a `sun.misc.Unsafe` field offset, a store-then-load handshake between threads that relies on release/acquire alone, or a reader of a release-published reference that reads it with plain access (a non-volatile field read or `VarHandle.get`). A counter written by many threads is G-14.5; an ordering dependency without a comment is G-7.13.

Keep the field `volatile` so that an ordinary field read (`this.value`, not `VALUE.get(this)`, which is the plain
access mode and has no ordering) is a volatile read. The single writer publishes with `setRelease`; readers use
`getAcquire` or a volatile read. Release/acquire does not order a store before a later load of a different
variable: a handshake where each side writes its own flag and then reads the other's (park and unpark, a
Dekker-style flag pair, two sequence barriers checking each other) uses volatile `set`/`get` or a
`VarHandle.fullFence()` between the store and the load, with a comment naming the pair. Keep `Atomic*` objects for
lifecycle and control state. `sun.misc.Unsafe` field offsets are deprecated for removal and warn on first use in
JDK 25. Publication outside a pool is G-7.15.

```java
// don't: VarHandle.get is the plain mode; the consumer may see the cursor before the slot it covers
long available() {
    return (long) VALUE.get(this);
}
// do: the single writer stores with release, readers load with acquire
void publish(final long cursor) {
    VALUE.setRelease(this, cursor);
}
long available() {
    return (long) VALUE.getAcquire(this);
}
```

### G-7.3 Hot shared fields get their own 128 bytes

**Scope:** skip unless worker pool · **From:** P3 · **Checked by:** measure, review · **Class:** rule

**Finding:** Two hot fields written by different threads on one cache line, shown by a profile or benchmark.

Pad by inheritance, with 16 `long`s (128 bytes) before and after the hot field, or use a 128-byte stride in arrays
(16 `long`s, 32 `int`s). HotSpot places a superclass's fields before its subclass's, but a subclass field of 4
bytes or less may fill the gap after a compressed header (offset 12 on JDK 25), before the padding: so the hot
field is a `long` or a `double`, and a hot `int` or reference is held in a `long` or padded with `@Contended` and
`-XX:-RestrictContended`. 128 bytes covers the 128-byte cache lines of Apple silicon and the adjacent-line prefetch
of x86, and matches HotSpot's `ContendedPaddingWidth`. Comment the padding as false-sharing avoidance, and keep it
only where a profile or benchmark shows the sharing (G-13.10).

```java
// don't: the producer's and the consumer's cursors share a cache line
final class Cursors {
    volatile long head;   // written by the consumer, read by the producer
    volatile long tail;   // written by the producer, read by the consumer
}
// do: 128 bytes on each side of the hot field
abstract class LhsPad {   // false-sharing padding: never read or written
    long p01, p02, p03, p04, p05, p06, p07, p08, p09, p10, p11, p12, p13, p14, p15, p16;
}
abstract class Tail extends LhsPad { volatile long tail; }   // tail: written by the producer, read by the consumer
abstract class RhsPad extends Tail {   // false-sharing padding: never read or written
    long q01, q02, q03, q04, q05, q06, q07, q08, q09, q10, q11, q12, q13, q14, q15, q16;
}
```

### G-7.4 A job returns "did useful work"; workers back off in tiers

**Scope:** skip unless worker pool · **From:** P3 · **Checked by:** review · **Class:** rule

**Finding:** A job that blocks, runs long, or throws from cleanup.

`true` resets the idle counter; consecutive idle passes escalate from `yield` to a 1 ms sleep to the configured
sleep. A job that clones itself per worker frees the clone idempotently. A serialised job uses a CAS run-guard so
the same instance assigned to N workers runs on at most one; losing the CAS returns `false`.

```java
// don't: join() holds the worker until the result arrives
public boolean run(final WorkerContext ctx) {
    process(pending.join());
    return true;
}
// do: return at once when the result is not there yet
public boolean run(final WorkerContext ctx) {
    if (!pending.isDone()) {
        return false;
    }
    process(pending.join());
    return true;
}
```

### G-7.5 Per-worker state is an array indexed by the pool-local worker id; stealers borrow a slot through a CAS probe and release it in `finally`

**Scope:** skip unless worker pool · **From:** P3 · **Checked by:** review · **Class:** defect

**Finding:** A borrowed worker slot not released in `finally`, or a spin loop without a cancellation check.

A slot leaked on an error path stays lost for as long as the owner lives. Spin loops between probes yield and
check for cancellation.

```java
// don't: a throwing task leaks the slot
final int slot = borrowSlot();
runOn(slot, task);
releaseSlot(slot);
// do
final int slot = borrowSlot();
try {
    runOn(slot, task);
} finally {
    releaseSlot(slot);
}
```

### G-7.6 Every wait is bounded, re-checks its condition in a loop, and keeps the interrupt status

**Scope:** everywhere · **From:** P5 · **Checked by:** review, test · **Class:** defect

**Finding:** A `LockSupport.park`, `Condition.await`, `Object.wait`, `Thread.join`, `Future.get`, `BlockingQueue.take` or `CountDownLatch.await` with no timeout on a thread that has no other way to be woken on shutdown; a lock acquired with no timeout or interrupt where the holder can block; a wait whose return is taken as the condition without re-checking it in a loop; a timed wait loop that restarts its full timeout on a wake-up; a close that waits for several things with one bound each instead of one deadline; a timed `get` relied on for its bound on a `ForkJoinPool` worker; an untimed `tryAcquire()` retry on a fair `Semaphore`; or an `InterruptedException` caught and neither handled as the stop signal nor restored with `Thread.currentThread().interrupt()`.

A wait returns for reasons other than its condition (a spurious wake-up, an old permit, an interrupt, a timeout),
so it sits in a loop that re-checks the condition and the cancellation state. Pass a blocker object so thread
dumps say what the thread waits on. Clamp remaining time to at least 1 ns: `parkNanos(<= 0)` returns at once. A
fair `Semaphore` is retried with `tryAcquire(0, unit)`: `tryAcquire()` barges ahead of queued waiters.

`CompletableFuture.get(timeout, unit)` on a `ForkJoinPool` worker first runs, inline, the async tasks still on
that worker's own queue, awaited or not; a blocking one holds the waiter past its timeout. A timed wait whose bound
matters does not run on a `ForkJoinPool` worker.

```java
// don't: each wait gets the whole bound, so the close can take executors × waitMillis
for (final ExecutorService executor : executors) {
    executor.awaitTermination(waitMillis, TimeUnit.MILLISECONDS);
}
// do: one deadline, each wait gets what is left of it
final long deadlineNanos = System.nanoTime() + TimeUnit.MILLISECONDS.toNanos(waitMillis);
for (final ExecutorService executor : executors) {
    executor.awaitTermination(Math.max(0L, deadlineNanos - System.nanoTime()), TimeUnit.NANOSECONDS);
}
```

### G-7.7 Halt is a visible flag, written before the wake-up

**Scope:** everywhere · **From:** P5 · **Checked by:** review, test · **Class:** defect

**Finding:** A halt flag that is not `volatile`, atomic or lock-guarded, a wake-up issued before the flag is written, `Thread.interrupt()` used to stop a worker that uses an `InterruptibleChannel` shared with other threads or kept past the task (a pooled `FileChannel`, a lock file's channel), a close that interrupts a write in progress before letting it finish within a bound, or shared resources freed before every worker has finished its cleanup.

Workers observe the flag at the next iteration, run their own cleanup in nested `try/finally` steps, and count
down the halt latch **last**; the pool frees shared resources only after that latch releases. `unpark` wakes a
thread but publishes nothing, and `notify` publishes only through the monitor both sides hold. An interrupt closes
an `InterruptibleChannel` for every user. A worker blocked in network I/O is woken by closing its socket or by its
read timeout (G-15.1). An owner's close lets a write in progress finish, bounded (`shutdown`, then
`awaitTermination`), before it interrupts; readers and waits are interrupted at once and treat the interrupt as the
halt signal.

```java
// don't: a plain flag, written after the wake-up
private boolean halted;
void close() {
    LockSupport.unpark(worker);
    halted = true;
}
// do
private volatile boolean halted;   // written by close(), read by the worker
void close() {
    halted = true;
    LockSupport.unpark(worker);
}
```

### G-7.8 On a hot path, locks are the last resort and read-mostly data is read without writing

**Scope:** hot path · **From:** P3, P5 · **Checked by:** review · **Class:** rule

**Finding:** On a hot path, a lock where a single owner, a snapshot or an optimistic read would do, or a read path that writes shared memory (a read-lock counter) without a measurement showing it beats the alternatives.

For read-mostly structures prefer, in order: an immutable snapshot behind a `volatile` reference that the writer
replaces (readers write nothing); `StampedLock` optimistic reads (`tryOptimisticRead`, `validate`); a read-write
lock. A spinning lock is used only on platform threads, with a bounded spin that calls `Thread.onSpinWait()` and
then parks (G-16.12), and only where a measurement shows it beats the alternatives (G-13.10). `synchronized` on a
small private lock object serves cold structural paths; `ReentrantLock` where a timed or interruptible acquire is
needed. A fair `Semaphore` retried with `tryAcquire()` is G-7.6.

```java
// don't: every read writes the read lock's shared counter
lock.readLock().lock();
try {
    return limits.of(key);
} finally {
    lock.readLock().unlock();
}
// do: readers load a snapshot the writer replaces whole
return limits.of(key);   // limits: a volatile reference to an immutable snapshot
```

### G-7.9 Single-owner latches when exactly one thread waits

**Scope:** skip unless worker pool · **From:** P3 · **Checked by:** review · **Class:** rule

**Finding:** A general latch with a waiter queue where exactly one thread waits.

No waiter queue; the count may go negative so producers can finish before the owner decides how many to wait for;
the waiting thread keeps running its own tasks while it waits.

```java
// don't: the one waiter parks in a waiter queue while its own tasks wait
final CountDownLatch done = new CountDownLatch(n);
submitAll(done);
done.await(waitMillis, TimeUnit.MILLISECONDS);
// do: the owner runs its own tasks until the count reaches zero
final AtomicInteger pending = new AtomicInteger(n);
submitAll(pending);
final long deadlineNanos = System.nanoTime() + TimeUnit.MILLISECONDS.toNanos(waitMillis);
while (pending.get() > 0 && !halted && System.nanoTime() - deadlineNanos < 0) {
    if (!runOwnTask()) {
        LockSupport.parkNanos(this, IDLE_NANOS);
    }
}
```

### G-7.10 Every thread has an owner and ends when its owner closes

**Scope:** everywhere · **From:** P5, P6 · **Checked by:** review, test · **Class:** defect

**Finding:** A platform thread or a thread pool created other than through the application's thread factory or the owner that closes it (`new Thread`, `Thread.ofPlatform()`, `Executors.*`, `new *ThreadPoolExecutor`, `new ForkJoinPool`), a platform thread per occurrence of repeated work, or a thread that outlives its owner's close. Virtual threads created per task under G-16.4, joined or cancelled by their owner, are not a finding. (An unnamed thread is G-7.14.)

Threads come from one factory per application, or from the owner that starts them. Repeated work goes to the
owner's own thread or strand, with at most one request waiting per key. A test that starts threads and joins them
with a bound before it returns is their owner. A test counts platform threads (`Thread.getAllStackTraces`) and
virtual threads through the owner's registry or `jcmd <pid> Thread.dump_to_file` after a close, and asserts the
budget.

```java
// don't: a new thread per request, kept by nobody
void refresh(final String key) {
    new Thread(() -> load(key)).start();
}
// do: the owner's strand takes the work, and the owner's close ends the strand
void refresh(final String key) {
    strand.execute(() -> load(key));
}
```

### G-7.11 Nothing blocks a thread that owns latency

**Scope:** everywhere · **From:** P3, P6 · **Checked by:** review, test, measure · **Class:** defect

**Finding:** A blocking call (process, network, read of unknown size, blocking file I/O: an open, read or write on a file, FIFO or device; a wait for a lock whose holder may block or run user code while holding it; a credential lookup) on a UI thread, event loop or single-writer loop. (A latency-owning thread with no stall measurement is G-14.12.)

A UI thread, an event loop or a single-writer state loop hands each of these off, and measures itself. A stall
over its budget is counted. One that runs past the hang limit the Apply section names (total time, default 5 × the
budget) is logged with its stack while it lasts.

```java
// don't: the event loop reads the file itself
void onOpen(final Path path) throws IOException {
    show(Files.readString(path));
}
// do: the owner's I/O strand reads, and the loop receives the text as an event
void onOpen(final Path path) {
    ioStrand.execute(() -> loop.post(readOrFailure(path)));
}
```

### G-7.12 Locks are never assumed reentrant, and never held across foreign callbacks

**Scope:** everywhere · **From:** P1, P3 · **Checked by:** review · **Class:** defect

**Finding:** Code that relies on re-acquiring a lock it already holds, or a lock held across a call to a callback, listener or overridable method supplied from outside the class.

Change the state under the lock, release it, then call out with what the callback needs.

```java
// don't: the listener runs under the lock and may take a lock of its own
synchronized (lock) {
    state = next;
    listener.changed(next);
}
// do
synchronized (lock) {
    state = next;
}
listener.changed(next);
```

### G-7.13 Every `volatile` field names its writer and readers, and every ordering dependency says so

**Scope:** everywhere · **From:** P1 · **Checked by:** review · **Class:** rule

**Finding:** A `volatile` field without a comment naming the threads that write it and the threads that read it, or code that depends on a memory ordering without a comment naming it.

The comment tells a single-writer field from a contended one.

```java
// don't
private volatile long position;
// do
private volatile long position;   // written by the tailer thread, read by the UI thread
```

### G-7.14 Every thread is named for its kind and its owner

**Scope:** everywhere · **From:** P1, P6 · **Checked by:** review · **Class:** rule

**Finding:** A thread, platform or virtual, started without a name that says its kind and its owner.

Thread dumps, profiles and JFR recordings show threads by name.

```java
// don't: shows as an unnamed virtual thread in a dump
loaders.add(Thread.ofVirtual().start(task));
// do
loaders.add(Thread.ofVirtual().name("loader-" + sessionId).start(task));
```

### G-7.15 Data handed to another thread is published by a release and read by an acquire

**Scope:** everywhere · **From:** P3 · **Checked by:** review · **Class:** defect

**Finding:** Data handed to another thread without a volatile or release write, or a lock, on the writer's side and a volatile or acquire read, or the same lock, on the reader's; or a store-then-load handshake between two threads (each writes its own flag, then reads the other's) that has neither volatile accesses on both sides nor a full fence between each side's store and load, or does not re-check its condition after its store.

A plain read may see a structure's fields at their default values, or never see a plain flag change. A structure
needs no fence of its own: the writer fills it, then publishes its reference with the release write, and the
reader dereferences it only after the acquire read. A grown array is published the same way. G-7.2 is the
data-path form inside a worker pool.

```java
// don't: plain fields; a reader may see the new size before the block it counts
private Block[] blocks = new Block[64];
private int size;
// do: the block first, then the volatile size that every reader reads first
private volatile Block[] blocks = new Block[64];   // written by the session's strand, read by any thread
private volatile int size;                         // written by the session's strand, read by any thread
void append(final Block block) {   // growth of a full array not shown
    final int n = size;
    blocks[n] = block;
    size = n + 1;
}
```

---

## 8. State machines and resumable I/O

*Scope:* G-8.1 to G-8.3 *skip unless* resumable I/O; G-8.4 and G-8.6 *skip unless* incremental parser;
G-8.5 *skip unless* pooled contexts.

### G-8.1 Resumable state is an `int` plus a dispatch table, not a call stack

**Scope:** skip unless resumable I/O · **From:** P5 · **Checked by:** review · **Class:** defect

**Finding:** A resumable step that sets its state after an operation that can park, so the resume skips or repeats work.

State constants chained `+ 1`; a table of resume actions indexed by state; `resume()` is
`actions.getQuick(state).run()`. Each step sets the state at its top, before anything that can throw the park
signal.

```java
// don't: the state is set after the read, so a park in it resumes the previous step
void readBody() throws ParkSignal {
    readFully(body);
    state = READ_BODY;
}
// do: the state first, so the resume re-enters this step
void readBody() throws ParkSignal {
    state = READ_BODY;
    readFully(body);
}
```

### G-8.2 Park signals are checked singleton exceptions that name the next operation

**Scope:** skip unless resumable I/O · **From:** P5 · **Checked by:** review · **Class:** defect

**Finding:** A park signal caught and swallowed, or state carried on the singleton signal.

`throw registerForRead()` stores any payload on the context (a disconnect reason as an `int`) and returns the
singleton. The outer loop maps each signal to a dispatcher operation.

```java
// don't: the connection never goes back to the dispatcher
try {
    resume();
} catch (final ParkSignal _) {
    attempts++;
}
// do
try {
    resume();
} catch (final ParkSignal signal) {
    dispatcher.park(context, signal.operation());
}
```

### G-8.3 Bookmark and reset for speculative writes into a fixed buffer

**Scope:** skip unless resumable I/O · **From:** P5 · **Checked by:** review, test · **Class:** defect

**Finding:** A write into a fixed buffer that cannot rewind on overflow. (An overflow error that does not name the setting to raise is G-5.3.)

On overflow, rewind to the last bookmark, flush what fit, re-run the step. A bookmark at buffer start means one
value exceeds the whole buffer: a hard error that names the setting to raise.

```java
// don't: an overflow leaves half a record in the buffer
writeRecord(sink, row);
// do
final int bookmark = sink.position();
try {
    writeRecord(sink, row);
} catch (final BufferOverflowException _) {
    sink.position(bookmark);
    flushAndRetry(row, bookmark);
}
```

### G-8.4 An incremental parser's held positions move with the buffer

**Scope:** skip unless incremental parser · **From:** P3 · **Checked by:** review, test · **Class:** defect

**Finding:** An incremental parser that keeps positions that do not move when the caller compacts the buffer.

After the caller compacts the buffer it calls `shift(n)` on the parser, which moves every held offset with the data.
(Windows and a result enum are G-8.6.)

```java
// don't: the entity window still points at the bytes that were there before compaction
void shift(final int n) {
    at -= n;
}
// do
void shift(final int n) {
    at -= n;
    entityLo -= n;
    entityHi -= n;
}
```

### G-8.5 A pooled context has four lifecycle verbs with distinct scopes

**Scope:** skip unless pooled contexts · **From:** P5 · **Checked by:** review · **Class:** defect

**Finding:** A pooled context returned without its security reset, or verbs whose scopes overlap.

A cheap constructor (acceptance runs on one thread) → `of(handle)` / `init()` per connection → `reset()` per
request → `clear()` when returned to the pool (the security reset) → `close()` to free resources. Pools are
thread-local, no locking.

```java
// don't: reset() is the per-request verb; the next connection sees this one's state
void release(final Context ctx) {
    ctx.reset();
    pool.push(ctx);
}
// do
void release(final Context ctx) {
    ctx.clear();
    pool.push(ctx);
}
```

### G-8.6 Byte-level parsers hand out windows and return an enum

**Scope:** skip unless incremental parser · **From:** P3 · **Checked by:** review · **Class:** rule

**Finding:** An incremental parser that copies entities out of the buffer, or returns booleans instead of a result enum.

`COMPLETE | UNDERFLOW | ERROR`. A 256-entry `boolean[]` control-byte table keeps the common byte on one branch;
entity views are `(lo, hi)` windows over the buffer.

```java
// don't: false means both "need more bytes" and "malformed", and the name is copied out
public boolean parseName(final byte[] buf, final int limit) {
    final int colon = indexOf(buf, at, limit, (byte) ':');
    name = new String(buf, at, Math.max(0, colon - at), StandardCharsets.US_ASCII);
    return colon >= 0;
}
// do: the name is the window (nameLo, nameHi) over the buffer
public ParseResult parseName(final byte[] buf, final int limit) {
    nameHi = indexOf(buf, at, limit, (byte) ':');
    if (nameHi < 0) {
        return ParseResult.UNDERFLOW;
    }
    nameLo = at;
    return ParseResult.COMPLETE;
}
```

---

## 9. Configuration and dependency boundaries

*Scope:* G-9.5 everywhere; G-9.2 *skip unless* facades; G-9.1, G-9.3 and G-9.4 *skip unless* configuration
interface.

### G-9.1 Configuration is an interface of primitive and `CharSequence` getters, one per subsystem, nested by composition, no setters

**Scope:** skip unless configuration interface · **From:** P5 · **Checked by:** review · **Class:** rule

**Finding:** A pool size, queue bound or buffer limit that bounds work in production code and is not read from the configuration.

Sizes and capacities come from getters.

```java
// don't: a literal pool size in production code
final ExecutorService workers = newWorkerPool(8);
// do
final ExecutorService workers = newWorkerPool(configuration.workerCount());
```

### G-9.2 OS, time and randomness sit behind small interfaces defaulting to stateless singletons

**Scope:** skip unless facades · **From:** P5 · **Checked by:** review · **Class:** rule

**Finding:** Direct use of the clock, file system or randomness where the repository has a facade for it, or a mocking library used to replace one.

A `FilesFacade`, a `Clock` with one method, a seedable `Rnd`, each with a production instance. A configuration
interface, where there is one, exposes them and consumers pull them from it at use time. Tests substitute one by
overriding a getter in an anonymous subclass.

```java
// don't: the wall clock read directly beside the repository's clock port
final long nowMillis = System.currentTimeMillis();
// do: through the port, which a test replaces with a fake
final long nowMillis = clock.millis();
```

### G-9.3 Three classes per configuration interface

**Scope:** skip unless configuration interface · **From:** P5 · **Checked by:** review · **Class:** rule

**Finding:** A component that reads configuration from a global instead of its constructor.

A `DefaultXxx` with literal returns (tests and embedding), an `XxxWrapper` that delegates every call to an
`AtomicReference<Xxx>` (selective override and hot reload), and the parsed production one. Components receive the
whole interface by constructor as a `private final` field.

```java
// don't: a global
private final int topN = Settings.GLOBAL.topN();
// do
private final AnalysisConfiguration configuration;
Analyzer(final AnalysisConfiguration configuration) {
    this.configuration = configuration;
}
```

### G-9.4 Settings are parsed once, validated at construction, and unknown keys rejected

**Scope:** skip unless configuration interface · **From:** P1, P5 · **Checked by:** review, test · **Class:** rule

**Finding:** A setting parsed more than once per configuration instance, validated after use, or an unknown key accepted silently in strict mode.

Keys are an enum carrying path, environment variable name and sensitivity; typed helpers `getInt(props, env, KEY,
default)` validate ranges and relations and throw one configuration exception naming the key; values are parsed
once into final fields; unknown keys are rejected in strict mode; cross-field validation runs at construction.
Argument parsing has the same shape and exposes an interface, not a `Map<String, String>`.

```java
// don't: parsed on every call, and a bad value fails at first use
public int topN() {
    return Integer.parseInt(props.getProperty("analysis.top.n", "10"));
}
// do: parsed and range-checked once, at construction
PropsAnalysisConfiguration(final Properties props, final Map<String, String> env) {
    topN = getInt(props, env, Key.TOP_N, 10);
}
public int topN() {
    return topN;
}
```

### G-9.5 A constructor must not call an overridable method

**Scope:** everywhere · **From:** P5 · **Checked by:** build, review · **Class:** defect

**Finding:** A constructor of a non-final class that calls a method a subclass can override, or an override that reads its own class's fields in a method a superclass constructor calls.

javac's `-Xlint:this-escape` (G-10.10) reports it for public extensible classes; review covers the rest. Where the
override must run from the superclass constructor, the subclass assigns the fields it reads, declared without an
initialiser, before `super(...)` (G-16.8); an anonymous class, which cannot, reads only fields of its outer instance.

```java
// don't: a subclass's label() runs before the subclass's fields are assigned
abstract class Row {
    final String text;
    Row() {
        text = label();
    }
    abstract String label();
}
// do: the subclass passes what the constructor needs
class Row {
    final String text;
    Row(final String label) {
        text = label;
    }
}
```

---

## 10. Style

*Scope:* everywhere, except G-10.7, which is hot path.

### G-10.1 Member order is mechanical

**Scope:** everywhere · **From:** P1 · **Checked by:** review · **Class:** rule

**Finding:** Members out of the band order the rule gives, or out of the order the Apply section's *member order* picks inside a band, in a file the change adds or reorders. Order kept where an initialiser reads another field, or for a sequence the rule lists, is not a finding.

Bands: static final fields → static fields → instance final fields → instance fields (each public > protected >
package > private) → static initialisers → constructors → public static methods → public methods → protected, then
package-private methods → private static methods → private methods → nested types. Inside a band the *member order*
is alphabetical (the default) or by caller: a private method right after the first method that calls it. Declaration
order is kept where an initialiser reads another field or the order carries meaning: chained constants (G-1.10), slot
offsets (G-1.8), tag ranges (G-1.9). Enforce with the IDE's arrangement rules or a formatter, not by hand.

```java
// don't
public final class Session {
    private long lastSeenNanos;
    private final String id;
    private static final String ID_PREFIX = "session-";

    public Session(final long n) { id = ID_PREFIX + n; }
}
// do
public final class Session {
    private static final String ID_PREFIX = "session-";
    private final String id;
    private long lastSeenNanos;

    public Session(final long n) { id = ID_PREFIX + n; }
}
```

### G-10.2 `final` on every declaration that is never reassigned: fields, locals and parameters

**Scope:** everywhere · **From:** P1 · **Checked by:** build, review · **Class:** rule

**Finding:** A declaration never reassigned and not `final`, in the shapes the rule lists.

Every declaration never assigned after it is declared carries `final`: a field, a local, a `try`-with-resources
variable, a basic-`for` initialiser, an enhanced-`for` variable, a catch parameter (single-type or multi-catch) and a
method or constructor parameter. Owned scratch objects are `private final X x = new X();`, reused for life. Bare stay
only mutable state (`data`, `pos`), a lambda parameter, a pattern variable, a local assigned after its declaration,
the parameters of a method without a body (`abstract`, `native`, interface), and padding fields that exist only for
layout (G-7.3). A bare declaration then means one thing: it is reassigned. A sweep over existing code is made by a
tool (G-13.9). Checkstyle's `FinalLocalVariable` (`config/checkstyle/checkstyle.xml`, 14.3.0) reports locals,
enhanced-`for` variables, single-type catch parameters and method and constructor parameters; fields,
`try`-with-resources variables, multi-catch parameters, basic-`for` initialisers, an unnamed (`_`) local and an
unnamed enhanced-`for` variable are left to review.

```java
public long sum(final LongList values, final int from) {
    long total = 0;                                  // reassigned: bare
    for (int i = from, n = values.size(); i < n; i++) {   // i is reassigned, and n shares its declaration: bare
        final long v = values.getQuick(i);
        total += v;
    }
    return total;
}
```

### G-10.3 Annotations: `@Override` always, nullability from one library used sparsely, `@SuppressWarnings` with its key and reason

**Scope:** everywhere · **From:** P1 · **Checked by:** review · **Class:** rule

**Finding:** A missing `@Override`, a nullability annotation from a second library, or `@SuppressWarnings` without its javac lint key or inspection id, wider than the declaration that needs it, or without a reason where the reason is not obvious from the line.

`@NotNull` / `@Nullable` from the Apply section's *nullability* library, on public API parameters where `null` has
defined behaviour and on returns that can be absent, not on every field. `@TestOnly` marks production accessors that
exist for tests. `@Override` includes interface `default` overrides; neither javac nor Checkstyle reports a missing
one (Error Prone's `MissingOverride` does).

```java
// don't
@SuppressWarnings("unchecked")
static <T> T first(final Object[] items) {
    return (T) items[0];
}
// do
static <T> T first(final Object[] items) {
    @SuppressWarnings("unchecked") // the caller filled items with T values only
    final T t = (T) items[0];
    return t;
}
```

### G-10.4 Javadoc only where the contract can surprise; comments say why

**Scope:** everywhere · **From:** P1 · **Checked by:** review · **Class:** rule

**Finding:** A comment that restates the code, javadoc that only restates the name and signature (a reader learns nothing the declaration does not say), or a surprising contract without javadoc. Tests follow G-11.7 instead.

A flag with a safety polarity says in its javadoc which value is safe. Inline comments give the reason, not a
narration, in the active voice naming the actor.

```java
// don't
/** Returns the size. */
public int size() { return pos; }

public long getQuick(final int i) { return data[i]; }
// do
public int size() { return pos; }

/** No bounds check: the caller keeps {@code 0 <= i < size()}; {@code get(i)} checks (G-1.6). */
public long getQuick(final int i) { return data[i]; }
```

### G-10.5 Names follow the conventions below

**Scope:** everywhere · **From:** P1 · **Checked by:** review · **Class:** rule

**Finding:** A name that breaks the conventions the rule lists.

- `is` / `has` for boolean accessors. A type of the repository's own with `isEmpty()` also offers `notEmpty()`;
  `!x.isEmpty()` on a JDK type is not a finding.
- Suffixes `Quick` (unchecked), `Quiet` (sentinel on failure), `At` (takes a raw `keyIndex`), `0` (private worker
  behind a public overload), `Impl` (production implementation of a facade), `Facade` (OS boundary), `Sink`
  (append-only writer); prefix `Direct` (off-heap).
- Plural nouns (`Chars`, `Numbers`, `Bytes`) for `final` static helper holders with private constructors.
- `NO_ENTRY_VALUE` / `*_NULL` for sentinels; `tlXxx` for every `static` `ThreadLocal`, `final` or not.
- `length()` is a char count, defined only by types that implement `CharSequence`; `size()` is a count of elements
  or bytes.
- A test class is `<Class>Test`; a test method's name states the behaviour it proves, in lowerCamelCase
  (`closesTheChannelOnTimeout`).

```java
// don't
private static final ThreadLocal<StringBuilder> SINK = ThreadLocal.withInitial(StringBuilder::new);

public int length() { return rowCount; }
// do
private static final ThreadLocal<StringBuilder> tlSink = ThreadLocal.withInitial(StringBuilder::new);

public int size() { return rowCount; }
```

### G-10.6 A new interface method is abstract unless one default is correct for every implementation; unsupported type getters are `final`

**Scope:** everywhere · **From:** P5 · **Checked by:** review · **Class:** rule

**Finding:** An abstract interface method added where a default correct for every implementation exists, or a type getter a subclass could wrongly override. (A default wrong for an existing implementation is G-10.13.)

A new interface method is a `default` when one answer, often the conservative one (`false`, `null`,
`UnsupportedOperationException`), is correct for every existing implementation; otherwise it is abstract or goes into
a new interface. Per-type abstract bases implement the whole interface once; unsupported type getters are `final` and
throw, so a subclass cannot "support" the wrong type.

```java
// don't
public abstract class IntValue implements Value {
    @Override public boolean getBool() { throw new UnsupportedOperationException(); }   // a subclass can answer
}
// do
public abstract class IntValue implements Value {
    @Override public final boolean getBool()   { throw new UnsupportedOperationException(); }
    @Override public long getLong()            { return Nulls.intToLong(getInt()); }   // widening allowed
    @Override public final int type()          { return Tag.INT; }
}
```

### G-10.7 On a hot path: no streams; lambdas only as one-time strategy objects or on setup paths

**Scope:** hot path · **From:** P3 · **Checked by:** measure, review · **Class:** rule

**Finding:** On a hot path, a stream, a capturing lambda or bound method reference (one that reads a local, a parameter or `this`) evaluated per call, or varargs, where a profile or benchmark shows its cost (G-13.10).

A capturing lambda or a bound method reference (`this::m`, `x::m`) allocates on every evaluation unless escape
analysis removes it; on a hot path it is created once in a constructor and stored. A non-capturing lambda or a static
or unbound method reference is linked once per call site and is not a finding. Nested types are `static` unless they
need the outer instance. `equals` / `hashCode` only on value and key types. Varargs and `Object[]` only in convenience
and test factories.

```java
// don't
final long bytes = rows.stream().filter(r -> r.tenant() == tenant).mapToLong(Row::sizeBytes).sum();
// do
long bytes = 0;
for (int i = 0, n = rows.size(); i < n; i++) {
    final Row r = rows.getQuick(i);
    if (r.tenant() == tenant) {
        bytes += r.sizeBytes();
    }
}
```

### G-10.8 Braces always, lines within the line limit, licence headers; current syntax where it costs nothing

**Scope:** everywhere · **From:** P1, P7 · **Checked by:** build, review · **Class:** rule

**Finding:** Missing braces, a line longer than the Apply section's *line limit* (`package` and `import` lines exempt), a missing licence header where the Apply section names one, or an older form where §16 gives a current one.

Braces always. A signature that does not fit the line limit wraps one parameter per line, the closing paren on its
own line. The licence header the Apply section names is on every file. Current forms: enhanced `switch` with arrows,
pattern variables in `instanceof`, pattern `switch` on `Throwable`, text blocks, records for immutable values except
per-event data on a hot path (G-1.8); §16 has the rest. The shared Checkstyle config checks braces and the line limit
(`lineLimit`, default 120); the header and the current forms are checked by review, or by a `Header` /
`RegexpHeader` module a repository adds with its own text.

```java
// don't
if (closed) return;
// do
if (closed) {
    return;
}
```

### G-10.9 Code and comments name no tool, agent or review finding

**Scope:** everywhere · **From:** P1 · **Checked by:** review · **Class:** rule

**Finding:** A class, method, variable or comment that names the tool, agent, review round or finding id that found or requested the code (`// fix for review finding T3`, `// suggested by the linter`). Names of tools the code uses or integrates with are not findings.

Who or what found the problem belongs in the commit message or the review.

```java
// don't
channel.close();                 // fix for review finding T3
Files.delete(path);
// do
channel.close();                 // the channel holds the file's lock; the delete needs it released
Files.delete(path);
```

### G-10.10 Compiler warnings are errors

**Scope:** everywhere · **From:** P5 · **Checked by:** build, review · **Class:** rule

**Finding:** A build without `-Xlint:all -Werror` and `-Xdoclint:all/private,-missing`, or an excluded lint category without its reason.

Each excluded lint category is named in the build file with its reason beside it. Doclint fails the build on a broken
`{@link}` or a malformed tag on any member, not on a missing comment (G-10.4 decides where one belongs).

### G-10.11 Imports name single types, in three groups

**Scope:** everywhere · **From:** P1 · **Checked by:** build, review · **Class:** rule

**Finding:** A wildcard import, a fully qualified type that could be imported, an unused import, or imports out of the group order. A fully qualified name in a `///` link, or an import order set by the formatter the Apply section's *import order* names, is not a finding.

A type is imported, never written fully qualified, except to tell apart two types with one simple name. Groups, in
this order, each sorted, a blank line between them: the JDK's own (`java`; every `javax` package, third-party ones
such as `javax.annotation` and `javax.inject` included; `jdk`; the exported `com.sun` packages such as
`com.sun.net.httpserver`, but not third-party `com.sun` artifacts such as `com.sun.jna`; `org.w3c.dom`,
`org.xml.sax`, `org.ietf.jgss`, `sun.misc`, `sun.reflect`, `netscape.javascript`), then third-party libraries, then
the Apply section's *project packages*. Static imports come last, sorted alphabetically as one group. A type named
only in a `///` doc comment is linked by its fully qualified name (`[java.util.Map]`) and not imported: Checkstyle
reads `{@link}` only in `/** */` comments (14.3.0), so `UnusedImports` reports such an import. Checkstyle checks
wildcards, unused imports and the order; a fully qualified type is left to review. A repository whose *import order*
names a formatter removes `CustomImportOrder` from its copy of the config.

```java
// don't
import dev.example.core.Engine;
import java.util.*;

interface Wiring { java.util.Map<String, Engine> byName(List<Engine> engines); }
// do
import java.util.List;
import java.util.Map;

import dev.example.core.Engine;

interface Wiring { Map<String, Engine> byName(List<Engine> engines); }
```

### G-10.12 A number in code says where it came from

**Scope:** everywhere · **From:** P2 · **Checked by:** review · **Class:** rule

**Finding:** A threshold, budget, capacity or timeout that changes observable behaviour (when work is refused, retried, timed out, dropped or flushed) and whose declaration has no comment saying what set it. A sizing hint that only affects allocation (an initial capacity, a copy-buffer size) is not a finding.

The javadoc or the comment on the declaration gives the measurement (what was measured, on what, with what margin)
or the requirement that set the number. A number nobody measured says so, and what would settle it.

```java
// don't
/** A stopped run's processes still alive this long after SIGTERM get SIGKILL. */
static final long KILL_AFTER_MILLIS = 2_000;
// do
/**
 * How long the statistics scan runs before it answers with the rows it reached: well under the 90 s statement
 * timeout. Not measured on a 5 M-row result; a timed scan of one wide text result would settle whether it is ever
 * reached.
 */
static final Duration STATS_LIMIT = Duration.ofSeconds(20);
```

### G-10.13 A `default` method is never wrong for an existing implementation

**Scope:** everywhere · **From:** P5 · **Checked by:** review · **Class:** defect

**Finding:** A `default` interface method whose answer is wrong for an existing implementation (a default `isMutable()` returning `false` with a mutable implementor).

"Compiles unchanged" is no evidence: a wrong default compiles and misleads every caller. Where implementations would
answer differently, the method is abstract (G-10.6).

```java
// don't
public interface Copyable {
    String copyText();

    default boolean canCopy() { return true; }   // enables Copy on an empty view
}
// do
public interface Copyable {
    String copyText();

    /** Whether there is anything to copy now. No default: each widget answers from its own state. */
    boolean canCopy();
}
```

---

## 11. Tests

*Scope:* everywhere; G-11.1 *skip unless* tracked resources, G-11.2 *skip unless* assertion builder,
G-11.3 *skip unless* facades. Examples use JUnit 5; the Apply section's *test framework* names another.

### G-11.1 Every test that can acquire a tracked resource runs inside a leak check

**Scope:** skip unless tracked resources · **From:** P5 · **Checked by:** test · **Class:** rule

**Finding:** A test of code that acquires a tracked resource and runs outside the leak check.

The check snapshots the resource counters before the body and asserts each unchanged after, naming the category that
leaked. For an on-heap tool the counters are the `AutoCloseable`s opened and closed, and the pooled and scratch
objects back at their baseline size.

```java
// don't
/// Proves a reader releases every buffer it took.
@Test
void readerReleasesBuffers() throws Exception {
    try (final Reader r = new Reader(cfg)) { r.readAll(); }
}
// do
/// Proves a reader releases every buffer it took.
@Test
void readerReleasesBuffers() throws Exception {
    assertNoLeak(() -> {
        try (final Reader r = new Reader(cfg)) { r.readAll(); }
    });
}
```

### G-11.2 One fluent assertion builder whose default path is the strict one

**Scope:** skip unless assertion builder · **From:** P1 · **Checked by:** review · **Class:** rule

**Finding:** A test that opts out of the strict assertion path without a stated reason.

`assertAnalysis(input).returns(expected)` runs the strongest battery (a second pass, a size cross-check, property
checks); each opt-out is a named method that takes the reason. Expected values are multiline text blocks.
`.fails(pos, msg)` asserts the error position.

```java
// don't
assertAnalysis(input).skipSecondPass().returns(expected);
// do
assertAnalysis(input)
        .skipSecondPass("the input ends mid-line; a second pass would read past it")
        .returns(expected);
```

### G-11.3 Fault injection is an anonymous subclass of the facade, failing on the Nth call or on a specific name, installed via the configuration for one test block

**Scope:** skip unless facades · **From:** P5 · **Checked by:** review · **Class:** rule

**Finding:** A mocking library, or fault injection that does not go through the facade.

Test doubles also track handle → name, so a leak report names the file.

```java
// don't
if (TestHooks.failIndexOpen) {                       // a test switch inside production code
    return -1;
}
// do
files = new TrackingFilesFacade() {
    @Override
    public long open(final CharSequence name) {
        return endsWith(name, ".idx") && failures.decrementAndGet() >= 0 ? -1 : super.open(name);
    }
};
```

### G-11.4 Randomness is a two-seed generator, seeds printed on every run and accepted back through system properties

**Scope:** everywhere · **From:** P2 · **Checked by:** test, review · **Class:** rule

**Finding:** A randomised test whose seed is not printed or cannot be replayed.

One generator per thread. Test order is randomised, so state one test leaks into another surfaces.

```java
// don't
final Random rnd = new Random();
// do
final long s0 = Long.getLong("test.seed0", System.nanoTime());
final long s1 = Long.getLong("test.seed1", System.nanoTime());
System.out.println("replay with [-Dtest.seed0=" + s0 + ", -Dtest.seed1=" + s1 + "]");
final Rnd rnd = new Rnd(s0, s1);
```

### G-11.5 Concurrency tests: a barrier to start, a latch with a timeout to join, atomics for outcomes asserted once on the main thread, a polling assertion with a deadline instead of `Thread.sleep`, races hunted with seeded repeat loops

**Scope:** everywhere · **From:** P2 · **Checked by:** review · **Class:** rule

**Finding:** `Thread.sleep` used to wait for a condition, or outcomes asserted on a worker thread. (An unbounded wait is G-11.10.)

A condition is awaited with a polling assertion that has a deadline (Awaitility, or the repository's own).

```java
// don't
Thread.sleep(500);
assertEquals(Tab.APPROVALS, loop.state().tab());
// do
Awaitility.await("the card in Approvals").atMost(Duration.ofSeconds(10))
        .until(() -> Tab.APPROVALS.equals(loop.state().tab()));
```

Each party at a barrier needs a thread of its own. The common `ForkJoinPool` has parallelism CPUs - 1 (at least 1),
and on JDK 25 `CompletableFuture.supplyAsync` without an executor runs there, so N tasks meeting at a
`CyclicBarrier(N)` on a runner with N CPUs or fewer block until the barrier times out. Start the parties on threads
the test creates, as below; a failure seen only on CI is reproduced with `-XX:ActiveProcessorCount` set to the
runner's CPU count. A worker records its first failure, an `Error` included (an `assert` under `-ea`), and the main
thread fails with it: JUnit does not fail a test for an exception on a thread it did not start.

```java
final CyclicBarrier start = new CyclicBarrier(threads);
final CountDownLatch done = new CountDownLatch(threads);
final AtomicInteger anomalies = new AtomicInteger();
final AtomicReference<Throwable> failure = new AtomicReference<>();      // the first one, an Error included
final ThreadFactory factory = Thread.ofPlatform().name("RingQueueTest-race-worker-", 0).factory();
final List<Thread> workers = new ArrayList<>();
boolean finished = false;
final List<String> stuck = new ArrayList<>();
try {
    for (int t = 0; t < threads; t++) {
        final Thread w = factory.newThread(() -> {
            try {
                start.await(10, TimeUnit.SECONDS);
                work(anomalies);
            } catch (final InterruptedException _) {
                Thread.currentThread().interrupt();             // cancelled: stop and keep the status
            } catch (final TimeoutException | BrokenBarrierException | RuntimeException | Error e) {
                failure.compareAndSet(null, e);
            } finally {
                done.countDown();
            }
        });
        workers.add(w);
        w.start();
    }
    finished = done.await(60, TimeUnit.SECONDS);
} finally {                                                     // runs on success, a timeout and a failure
    for (final Thread w : workers) {
        w.interrupt();                                          // every worker first, so none waits on another
    }
    for (final Thread w : workers) {
        if (!w.join(Duration.ofSeconds(10))) {                  // each joined with a bound
            stuck.add(w.getName());
        }
    }
}
if (failure.get() != null) {
    throw new AssertionError("worker failed [threads=" + threads + "]", failure.get());
}
assertTrue(
        finished && stuck.isEmpty(),
        "workers did not finish or stop [finished=" + finished + ", stuck=" + stuck + "]"
);
assertEquals(0, anomalies.get());
```

### G-11.6 Heavy fixtures are static per class; every mutable piece is reset before each test (`@BeforeEach`); overrides go through a typed `Overrides` object the test configuration consults live

**Scope:** everywhere · **From:** P1, P5 · **Checked by:** review · **Class:** rule

**Finding:** A `Closeable` in a test that is neither in `try`-with-resources nor a per-class fixture closed in `@AfterAll` (or by an extension), mutable shared state not reset per test, or a copied test where a parameter would do.

A heavy fixture (an embedded database, a server) is opened in `@BeforeAll` and closed in `@AfterAll`, which closes
what was opened even when the start failed half-way (a fixture still `null` is skipped, so the start's failure is
the one reported). The `Overrides` object applies where the repository has a configuration interface (§9); otherwise
a test passes its settings through the constructor or factory. Parameterise over modes rather than copy tests. Narrow
unit tests need no base class.

```java
// don't
final Connection c = db.connect();
assertEquals(1, c.count("t"));
// do
try (final Connection c = db.connect()) {
    assertEquals(1, c.count("t"));
}
```

### G-11.7 Tests are documented with Markdown comments

**Scope:** everywhere · **From:** P1 · **Checked by:** review · **Class:** rule

**Finding:** A test class or test method without a `///` comment, or a `/** */` comment on one.

A `///` comment (JDK 23, JEP 467) above every test class and every `@Test`, `@ParameterizedTest`, `@RepeatedTest`
and `@TestFactory` method says what the test proves. A repository may count the misses with a checker of its own.

```java
// don't
/** Tests close. */
@Test
void close() { assertTrue(Buffers.closeTwice()); }
// do
/// Closing a buffer twice frees its memory once.
@Test
void closingTwiceFreesOnce() { assertTrue(Buffers.closeTwice()); }
```

### G-11.8 Tests never touch the user's data

**Scope:** everywhere · **From:** P5 · **Checked by:** review, test · **Class:** defect

**Finding:** A test that reads or writes the user's home data, keychain or configuration without a named flag, or writes the user's preference store other than to a node named for tests, removed after, under a named flag.

Each test gets its own temporary root.

```java
// don't
/// Saved settings load back unchanged.
@Test
void settingsRoundTrip() throws Exception {
    final Path file = Path.of(System.getProperty("user.home"), ".app", "settings.json");
    assertEquals("{}", Settings.roundTrip(file));
}
// do
/// Saved settings load back unchanged.
@Test
void settingsRoundTrip(@TempDir final Path home) throws Exception {
    assertEquals("{}", Settings.roundTrip(home.resolve("settings.json")));
}
```

### G-11.9 An absence is asserted after an event that orders it

**Scope:** everywhere · **From:** P2 · **Checked by:** review · **Class:** rule

**Finding:** A test that asserts something did not happen after a fixed wait, with no later event that orders it and no comment stating the window and why it suffices.

A slow machine makes the fixed wait pass for the wrong reason: the event had not happened yet. Wait for a later event
the absent one would precede (a later message, a barrier, a state the code reaches after it), then assert.

```java
// don't
Thread.sleep(400);
assertFalse(pending.isDone());
// do
Awaitility.await("the card in Approvals").atMost(Duration.ofSeconds(10))
        .until(() -> Tab.APPROVALS.equals(loop.state().tab()));   // shown after the call arrived
assertFalse(pending.isDone());                                      // and the call waits for the user
```

### G-11.10 A test waits with a bound

**Scope:** everywhere · **From:** P5 · **Checked by:** review · **Class:** defect

**Finding:** A `join`, `await`, `get`, `take` or other wait in a test with no timeout.

A wait without a bound hangs the build until its own timeout kills the fork, and reports nothing about the cause.

```java
// don't
stop.set(true);
reader.join();
// do
stop.set(true);
assertTrue(reader.join(Duration.ofSeconds(10)), "reader did not stop [timeoutSeconds=10]");
```

---

## 12. Applying the standard in a repository

*Scope:* everywhere.

Each repository keeps one Apply section (a file, or a section of its architecture document) with these parts, in this
order. Rules refer to a part by its name.

- **Version.** The tag of this standard it follows, linked, and its JDK version. A repository follows the exact tag it
  names; moving to a later tag, patch included, is a change to its Apply section. A repository on an older JDK lists,
  under *not applied*, the rules its JDK cannot express; they are not reported.
- **Hot paths.** The code this repository treats as hot path, by package or class, with the measurement that put it
  there.
- **Applied.** What was applied, when, and how it is enforced (build, test, checker); a rule whose check the build does
  not run is listed as checked by review.
- **Departures.** Rule IDs, the decision, and why. Changing one is a design change, not a local edit. Departures from
  *defect* rules are recorded with the failure they accept and are still reported.
- **Not applied.** Rule IDs that do not fit the repository, with the reason, and rules not applied yet, with the plan.
  Findings against a rule not applied yet are still reported; only a departure changes what a finding is.
- **Project packages** (G-10.11): the pattern that names the project's own imports; a repository with no packages of
  its own leaves it out.
- **Member order** (G-10.1): inside a band, alphabetical or by caller.
- **Import order** (G-10.11): the formatter that owns it, if any.
- **Preview features**, if any are enabled, by name (G-16.10).
- **Doc comments** in main code: `///` or `/** */` (G-16.11).
- **Nullability**: the one annotation library, if any (G-10.3).
- **Licence header**: the exact text (G-10.8).
- **Logging**: `System.Logger` (G-6.5) or the recorded departure, and the hot-path logger, if any (§6).
- **Metrics**: where a count or a bound's usage is read when the repository has no metrics system (a metrics
  endpoint, a periodic log line, a health view).
- **Test framework**, and the per-test and per-class setup and teardown annotations (G-11.6).
- **Entry points** of subsystems, by package (G-5.4).
- **Configuration interface** of the repository's own, if any (§9).
- **Latency budgets** of the operations that have one (G-14.6).
- **Hang limit**: the total time an operation runs before it counts as hung, its budget included; default 5 × its
  latency budget.
- **Line limit** (G-10.8), in characters. It applies to every line except `package` and `import` lines; Checkstyle's
  `LineLength` reads it as the property `lineLimit`.

The repository's agent instructions (`AGENTS.md`, `CLAUDE.md`) point to this standard's version and to the Apply
section, so an agent reads both before it writes code.

Where the Apply section is missing or does not give a value, these defaults hold: no project packages; member order
alphabetical; import order the standard's (G-10.11); no preview features; doc comments `/** */`; no nullability
library; logging `System.Logger`; test framework JUnit 5; hang limit 5 × the budget; line limit 120 characters; no hot
paths. The licence header and metrics have no default: without an Apply value, G-10.8's header clause is not checked.

### G-12.1 A repository that follows this standard has an Apply section

**Scope:** everywhere · **From:** P1, P5 · **Checked by:** review · **Class:** rule

**Finding:** A repository whose agent instructions or documentation claim this standard and that has no Apply section, an Apply section without the version it follows, agent instructions that do not point to the Apply section, or an *applied* entry claiming enforcement by a check the repository does not run.

The site is the repository root, or the entry at fault. Without an Apply section an agent cannot tell a departure from
a violation or a hot path from a cold one, and applies the defaults above.

---

## 13. Changing existing code

*Scope:* everywhere. These rules govern how code is changed; sections 1 to 11 and 14 to 16 govern what the result
looks like.

### G-13.1 Read the code around a change before writing it

**Scope:** everywhere · **From:** P4, P5 · **Checked by:** review · **Class:** rule

**Finding:** A new helper, type or constant that duplicates one already in the class, its package or the module's
shared helpers.

Before adding code, read the class, its package, its callers and the module's shared helpers, and reuse what exists. A
private helper a second class now needs moves to the shared place and both call it; no parallel copy is written. A
duplicate costs twice in every later fix and optimisation.

### G-13.2 Follow the surrounding idiom; one idiom per concept

**Scope:** everywhere · **From:** P1, P4, P5 · **Checked by:** review · **Class:** rule

**Finding:** A change that introduces a second way of expressing a concept the file or module already expresses one way
(error handling, lifecycle, threading, logging, null handling, naming).

A wrong idiom is changed everywhere it occurs, in a change of its own, or not at all; a mixture is worse than either.
Where the idiom conflicts with a rule and the Apply section records no departure, the change follows the idiom and
reports the conflict: the rule ID, the file, and a proposal (a departure, or a separate change that moves the whole
file or module to the rule under G-13.9).

### G-13.3 Improve what you touch only when the gain is shown and worth the diff

**Scope:** everywhere · **From:** P2, P4 · **Checked by:** review · **Class:** rule

**Finding:** A refactor or clean-up in a change with no stated evidence of its gain, or one mixed into a behaviour
change; or a defect seen in the changed lines and left without a fix or a note.

The gain is shown by a test that failed before, a measurement, or a removed duplicate, defect or concept, and is worth
it when it outweighs the reviewer's reading and the risk of the edit. An improvement outside the task goes into its own
commit with its evidence in the message.

### G-13.4 Fix a defect at its cause and at every call site, without new structure for one caller

**Scope:** everywhere · **From:** P5 · **Checked by:** review · **Class:** rule

**Finding:** A fix applied at one call site while other call sites keep the defect, or a shared helper, layer or
option introduced for a single call site.

Search for every site with the same defect before fixing one. Prefer the local, explicit fix (`top + 1L` over a new
overflow helper another module must import) unless two or more sites need it.

### G-13.5 Add no surface nobody asked for

**Scope:** everywhere · **From:** P5 · **Checked by:** review · **Class:** rule

**Finding:** A setting, option, metric, public method or extension point that no requirement asks for, or a method in production code that only tests call and is not marked `@TestOnly` (G-10.3).

Every addition is code to read, test, document and keep compatible. Cut what another mechanism already covers before
adding a new one.

### G-13.6 Agree with another component by reading its output, never by copying its rules

**Scope:** everywhere · **From:** P2, P3 · **Checked by:** review, test · **Class:** defect

**Finding:** Code that re-implements a marshaller's, parser's, loader's or protocol peer's rules (escaping, ordering,
defaults) to predict its output, instead of calling it or parsing what it really produces.

A second copy of another component's rules fails on the first input where the two disagree. Render through the real
component, parse its real output, and test against it.

```java
// don't: predicts how Properties.store escapes; wrong for '=', ':', '#', '!' and line breaks
final String line = key + "=" + value.replace("\\", "\\\\");

// do: write through Properties and read its output back
final StringWriter out = new StringWriter();
props.store(out, null);
final Properties back = new Properties();
back.load(new StringReader(out.toString()));
```

### G-13.7 A check asserts what something means, not how it is written

**Scope:** everywhere · **From:** P1, P3 · **Checked by:** review, test · **Class:** defect

**Finding:** A validation or a test assertion that depends on representation where meaning was intended: substring
search in serialised text, list order or identity where order carries no meaning, byte counts across two encodings.

State the property in one sentence and assert it on parsed values. An assertion that mentions ordering, escaping,
whitespace or a container's shape asserts a representation and will refuse something legitimate.

```java
// don't: passes only while the writer pretty-prints with " : "
final String json = Files.readString(home.resolve("panels.json"));
assertThat(json).contains("\"file\" : \"lane spec.md\"");

// do: parse what was written and assert the value
final JsonNode panels = new ObjectMapper().readTree(home.resolve("panels.json").toFile());
assertThat(panels.get(0).get("file").asText()).isEqualTo("lane spec.md");
```

### G-13.8 Every behaviour change comes with a test that fails without it

**Scope:** everywhere · **From:** P2, P3 · **Checked by:** test, review · **Class:** rule

**Finding:** A change to behaviour (a fix, a feature, a changed default) whose tests pass before and after it.

The test targets the behaviour, not the implementation: a fix's test reproduces the reported failure. Timing-dependent
behaviour is tested by counts and states, not sleeps (G-11.5).

### G-13.9 Mechanical changes are made by a tool, proven by the build, and committed alone

**Scope:** everywhere · **From:** P1, P4 · **Checked by:** build, review · **Class:** rule

**Finding:** A sweep (adding `final`, reordering imports, renaming across files, reformatting) made by hand, or mixed
with any other change.

A tool applies the change, the build and the full test suite prove it, and a second run of the tool reports nothing
left. The commit holds only that change, so a reviewer can trust it without reading every line.

### G-13.10 A performance claim states its measurement

**Scope:** everywhere · **From:** P2 · **Checked by:** measure, review · **Class:** rule

**Finding:** A change justified by speed, allocation or latency with no before-and-after numbers, or numbers without the
method, the machine and the load.

Measure with a harness that defeats dead-code elimination and warm-up (JMH for code, a profiler or JFR for a running
system). Report the median and spread, the machine, its load during the run and the command. Keep a change for speed
only if the gain exceeds the noise.

### G-13.11 Latency under load is measured open-loop

**Scope:** everywhere · **From:** P2 · **Checked by:** measure · **Class:** rule

**Finding:** A latency figure from a closed-loop client (one that waits for each response before sending the next), reported without correction for coordinated omission.

A closed-loop client sends less while the server stalls, so the stall hides from the histogram. A load test sends
on a schedule independent of the responses, or corrects for the missed sends (HdrHistogram's
`recordValueWithExpectedInterval`), and reports percentiles up to the maximum (G-14.3).

### G-13.12 A change to a public API, a serialised form or a default is checked for compatibility

**Scope:** everywhere · **From:** P4, P5 · **Checked by:** build, review · **Class:** rule

**Finding:** A change to a public signature of a published library, to a serialised or wire form, or to a default value, with no compatibility check and no changelog entry (or the release notes or design record the repository keeps for changes).

A binary-compatibility check against the last release (japicmp, revapi) runs in CI for published libraries. A changed
default is a behaviour change (G-13.8) and is recorded with the change, because callers who never set the value get
the new behaviour without changing a line.

---

## 14. Observability

*Scope:* each rule's Scope line. A metric is an aggregate kept per name and label set. A record per event is an
event, which G-14.3 and G-14.4's label clause do not cover.

### G-14.1 A path that does durable or remote work logs its whole lifecycle

**Scope:** everywhere except hot path · **From:** P6 · **Checked by:** review · **Class:** rule

**Finding:** A path that accepts, queues, sends, persists or executes work on behalf of someone else and logs only its failures, or logs steps without one key that ties them together. A lifecycle recorded where an operator reads it (an audit log, a history view), said where, is not a finding.

Log at INFO, keyed by one id (request, command, message or job): accepted, handed on, completed, and each non-success
outcome with what happens next (retried, kept, dropped). User data is logged by id, not content. On a hot path it
is counted (G-14.7) and a JFR event (G-14.6), not logged per item.

```java
// don't
if (!commands.offer(command)) {
    LOG.log(Level.WARNING, "queue full");
}
// do
LOG.log(Level.INFO, "command accepted [id={0}]", command.id());
if (!commands.offer(command)) {
    LOG.log(Level.WARNING, "command dropped, queue full [id={0}]", command.id());
}
```

### G-14.2 A bound that can refuse work shows its usage

**Scope:** skip unless long-running service · **From:** P6 · **Checked by:** review · **Class:** rule

**Finding:** A bound (queue, pool, cache, buffer or rate limit) that, when reached, refuses, delays or drops work a user or peer asked for, and whose usage cannot be read beside its limit.

Expose usage and limit together (queue depth and capacity, permits in use and total) as a metric or where the
Apply section's *metrics* says.

```java
// don't
private final BlockingQueue<Job> jobs = new ArrayBlockingQueue<>(JOBS_CAPACITY);
// nothing reports jobs.size() beside JOBS_CAPACITY
// do
private final BlockingQueue<Job> jobs = new ArrayBlockingQueue<>(JOBS_CAPACITY);

String health() {
    return "jobs [depth=" + jobs.size() + ", capacity=" + JOBS_CAPACITY + "]";
}
```

### G-14.3 Latency is a distribution, never only an average

**Scope:** everywhere · **From:** P2, P6 · **Checked by:** review · **Class:** rule

**Finding:** A latency or duration recorded only as a mean, a sum or a last value.

Record a histogram from which percentiles and the maximum can be read. The tail is where users wait; a mean hides it.

```java
// don't
totalNanos += System.nanoTime() - startNanos;
count++;
// do
latencyNanos.record(System.nanoTime() - startNanos);                   // a histogram
final long p99Nanos = latencyNanos.percentile(0.99);
```

### G-14.4 Metric names carry their unit; labels have bounded cardinality

**Scope:** everywhere · **From:** P5, P6 · **Checked by:** review · **Class:** rule

**Finding:** A metric name without its unit or kind, or a label whose values come from user input, identifiers, paths,
messages or anything else without a fixed bound.

Name the unit and kind in the name (`…_seconds`, `…_bytes`, `…_total`) and keep labels to small, closed sets: an
unbounded label grows the metric store with traffic.

```java
// don't
metrics.counter("requests", "path", request.path()).increment();
metrics.timer("latency").record(elapsedNanos);
// do
metrics.counter("http_requests_total", "method", request.method()).increment();
metrics.timer("http_request_duration_seconds").record(elapsedNanos, TimeUnit.NANOSECONDS);
```

### G-14.5 Counters on a hot path do not share a contended write

**Scope:** hot path · **From:** P3, P6 · **Checked by:** measure, review · **Class:** rule

**Finding:** One counter (an `Atomic*`, field updater, `VarHandle` or `volatile` field that is incremented, or a counter under a lock) written by many threads per event, with no measurement showing the contention is negligible. Claim sequences and run-guards (§7) are not counters.

Use `LongAdder`, or per-worker counters summed on read: one shared counter is a cache line every writing core
contends for. Measure it (G-13.10) before keeping it. A count that only needs to be approximate says so, and takes
the cheaper structure.

```java
// don't
private final AtomicLong messages = new AtomicLong();                  // every worker writes this one cache line

void onMessage() {
    messages.incrementAndGet();
}
// do
private final LongAdder messages = new LongAdder();                    // each worker writes its own cell

void onMessage() {
    messages.increment();
}
```

### G-14.6 Operations whose latency matters emit JFR events

**Scope:** skip unless latency budget · **From:** P6 · **Checked by:** review · **Class:** rule

**Finding:** An operation with a latency budget and no JFR event, or hand-written timing that only logs a duration. A histogram metric (G-14.3) beside the event is not a finding.

Define a `jdk.jfr.Event` subclass per operation with a stable `@Name`, `@Label` and the fields an analysis needs (the
key, the size, the outcome); `begin()`/`commit()` around the operation; thresholds set by configuration, not code. A
disabled event costs a clock read in `begin()`, an enabled check in `commit()` and the event object, which escape
analysis removes only when the code inlines; compute expensive fields only under `shouldCommit()`, and measure the
disabled cost on a hot path (G-13.10).

```java
// don't
final long startNanos = System.nanoTime();
flush(batch);
LOG.log(Level.DEBUG, "flushed [nanos={0}]", System.nanoTime() - startNanos);
// do
final FlushEvent event = new FlushEvent();                             // @Name("app.Flush") @Label("Flush")
event.begin();
flush(batch);
event.batchSize = batch.size();
event.commit();
```

### G-14.7 Failures are counted, and a recurring failure is not logged per occurrence

**Scope:** skip unless long-running service · **From:** P6 · **Checked by:** review · **Class:** rule

**Finding:** A failure class with no counter, or a failure that can recur per event logged once per occurrence without
a rate limit or aggregation.

Count each failure class, as a metric or where the Apply section's *metrics* says. Log the first occurrence with its
exception, then aggregate (count and last cause per interval).

```java
// don't
} catch (final IOException e) {
    LOG.log(Level.WARNING, "send failed [peer=" + peer + "]", e);
}
// do
} catch (final IOException e) {
    if (sendFailures.getAndIncrement() == 0) {
        LOG.log(Level.WARNING, "send failed, later failures counted [peer=" + peer + "]", e);
    }
}
```

### G-14.8 Every log line and metric has a reader

**Scope:** everywhere · **From:** P5, P6 · **Checked by:** review · **Class:** rule

**Finding:** A metric, gauge or log line that answers no question an operator or developer would ask, or duplicates one
that does.

The javadoc, the metric description or the log call's message names the question.

### G-14.9 Durations come from a monotonic clock and are compared by subtraction

**Scope:** everywhere · **From:** P1, P3 · **Checked by:** review · **Class:** defect

**Finding:** A duration or timeout computed from wall-clock time, or `System.nanoTime()` values compared with `<` or `>` instead of by subtraction (`t1 - t0 < 0`). (A time value without its unit is G-14.13.)

Measure durations with `System.nanoTime()`, whose values may wrap: a deadline is `start + timeout`, and it has passed
when `System.nanoTime() - deadline >= 0`. Wall-clock time is only for timestamps a human or another system reads, in
UTC, said where printed.

```java
// don't
if (System.currentTimeMillis() > deadlineMillis) {
    return false;
}
// do
if (System.nanoTime() - deadlineNanos >= 0) {                         // nanoTime values may wrap
    return false;
}
```

### G-14.10 The trace context crosses process boundaries

**Scope:** skip unless remote calls · **From:** P6 · **Checked by:** review, test · **Class:** rule

**Finding:** An outgoing call or message that does not carry the current trace or request id, or a receiver that starts a new one when an id arrived.

The id of G-14.1 travels in every outgoing request or message (W3C `traceparent`, or the protocol's own header) and is
read back on receipt, so one operation's logs, events and spans join across processes.

```java
// don't
final HttpRequest request = HttpRequest.newBuilder(uri).timeout(timeout).build();
return client.send(request, BodyHandlers.ofString());
// do
final HttpRequest request = HttpRequest.newBuilder(uri).timeout(timeout)
        .header("traceparent", trace.traceparent())
        .build();
return client.send(request, BodyHandlers.ofString());
```

### G-14.11 A long-running service runs a bounded continuous JFR recording

**Scope:** skip unless long-running service · **From:** P6 · **Checked by:** review · **Class:** rule

**Finding:** A service launched without a continuous recording, or with one that has no age or size bound.

`-XX:StartFlightRecording` with `maxage` and `maxsize`, and settings that enable lock, park, pinning and allocation
events with thresholds, so a stall can be read after it happened. The JDK's `default` and `profile` settings record
every environment variable, every system property and the command line (`jdk.InitialEnvironmentVariable`,
`jdk.InitialSystemProperty`, `jdk.JVMInformation`), secrets included: the recording is written owner-only and handled
as a secret, and turning those events off does not make it safe to share.

### G-14.12 A thread that owns latency measures its own stalls

**Scope:** skip unless latency budget · **From:** P6 · **Checked by:** review, test · **Class:** rule

**Finding:** A UI thread, event loop or single-writer loop whose stalls over its budget are not counted, or whose stall past the hang limit is not logged with its stack while it lasts.

The hang limit is the Apply section's *hang limit*. A watchdog thread probes the loop on a fixed period, so a loop
that never returns is still seen (G-7.11).

```java
// don't: a stall is measured only once the loop is free again; a loop that never returns is never seen
final long startNanos = System.nanoTime();
handle(event);
stalls.record(System.nanoTime() - startNanos);
// do: a watchdog thread probes the loop and logs the stall while it lasts
void probe() {   // on the watchdog thread, every PROBE_MILLIS
    // busy is read before startNanos, which the loop writes before busy: the elapsed time is never overstated
    if (busy && !reported && System.nanoTime() - startNanos - hangLimitNanos > 0) {
        reported = true;   // the loop clears it when the event returns: one line per stall, not one per probe
        hangs.increment();
        LOG.log(Level.WARNING, "loop stalled [stack=" + Arrays.toString(loop.getStackTrace()) + ']');
    }
}
```

### G-14.13 A time value carries its unit

**Scope:** everywhere · **From:** P1 · **Checked by:** review · **Class:** rule

**Finding:** A numeric time value (field, parameter, local, setting) whose name does not carry its unit.

`timeoutMillis`, `startNanos`; off the hot path a `Duration` or `Instant` carries the unit in its type.

```java
// don't
private final long timeout = 5_000;
private long startTime;
// do
private final long timeoutMillis = 5_000;
private long startNanos;
```

---

## 15. Distributed systems

*Scope:* each rule's condition (remote calls, messaging, shared state across processes, persisted or wire formats,
batch or fan-out calls); G-15.6 and G-15.11 everywhere.

### G-15.1 Every remote call has a deadline

**Scope:** skip unless remote calls · **From:** P5 · **Checked by:** review, test · **Class:** defect

**Finding:** A remote call, connect or read with no timeout; a timeout not derived from the caller's remaining deadline; or a retry loop whose attempts and backoff can outlast it. A cancel the user can always reach, unblocking the call within a stated bound, is a bound.

Each hop's timeout is the smaller of its own and the caller's remaining deadline less a margin (a `System.nanoTime()`
deadline in process, a remaining budget on the wire); a hop with no budget left fails without calling. A request
answered through a handle carries an expiry at which the remote side stops.

```java
// don't
final HttpRequest request = HttpRequest.newBuilder(uri).timeout(Duration.ofSeconds(30)).build();
return client.send(request, BodyHandlers.ofString());
// do
final long remainingNanos = deadlineNanos - System.nanoTime() - MARGIN_NANOS;
if (remainingNanos <= 0) {
    throw new TimeoutException("no budget left [uri=" + uri + "]");
}
final HttpRequest request = HttpRequest.newBuilder(uri).timeout(Duration.ofNanos(remainingNanos)).build();
return client.send(request, BodyHandlers.ofString());
```

### G-15.2 Retries are bounded, reconnects stop on close; both back off with jitter

**Scope:** skip unless remote calls · **From:** P3, P5 · **Checked by:** review, test · **Class:** defect

**Finding:** A request retried without an attempt limit, exponential backoff and jitter, on an error not classified as retryable, or for an operation neither idempotent nor carrying an idempotency key; or a kept-open connection that reconnects without a stop condition (close or cancel), capped backoff and jitter.

Retryable errors are timeouts, unavailable and throttled; rejected and invalid are not. A kept-open connection has no
attempt limit: a limit turns a transient outage into a permanent one.

```java
// don't
while (!connect()) {
    Thread.sleep(1_000);
}
// do
long backoffMillis = INITIAL_BACKOFF_MILLIS;
while (!closed && !connect()) {
    Thread.sleep(ThreadLocalRandom.current().nextLong(backoffMillis + 1));      // full jitter
    backoffMillis = Math.min(MAX_BACKOFF_MILLIS, backoffMillis * 2);
}
```

### G-15.3 Only one layer retries an operation

**Scope:** skip unless remote calls · **From:** P5 · **Checked by:** review · **Class:** defect

**Finding:** An operation retried both by a client library and by its caller, or by more than one layer of a call
chain.

Retries multiply across layers: three layers of three attempts make twenty-seven calls into a peer that is already
failing. Name the layer that retries; the others fail fast.

```java
// don't: the store's client already makes 3 attempts; this loop makes them 9
for (int attempt = 0; attempt < 3; attempt++) {
    if (store.put(row)) {
        return;
    }
}
// do: the client is the one layer that retries; its caller fails fast
if (!store.put(row)) {
    throw new IllegalStateException("put failed after the client's retries [row=" + row.id() + ']');
}
```

### G-15.4 Consumers match their delivery semantics: an at-least-once consumer is idempotent

**Scope:** skip unless messaging · **From:** P1, P3 · **Checked by:** review, test · **Class:** defect

**Finding:** An at-least-once consumer that is not idempotent, or an effectively-once claim whose deduplication record and effect do not commit atomically. (A producer or consumer that does not state its semantics is G-15.14.)

At-least-once delivery means duplicates: the consumer deduplicates by a key or makes its effect idempotent.
Deduplication gives effectively-once only when the deduplication record and the effect commit atomically (one
transaction, or the message id as the effect's own key in a conditional write), and the deduplication state outlives
the longest redelivery delay the broker allows. State where that state lives and how long.

```java
// don't: a redelivered event charges the account twice
void onEvent(final PaymentEvent event) {
    ledger.charge(event.account(), event.amountCents());
}
// do: the event id keys the charge in one conditional write, so a redelivery changes nothing
void onEvent(final PaymentEvent event) {
    ledger.chargeIfAbsent(event.id(), event.account(), event.amountCents());
}
```

### G-15.5 Ordering is per key, and stated

**Scope:** skip unless messaging · **From:** P1, P3 · **Checked by:** review · **Class:** defect

**Finding:** Code that relies on an order across keys, partitions, connections or nodes that the system does not
guarantee.

State which order is guaranteed (per key, per connection, per partition) and rely on nothing wider.

```java
// don't: two keys, two partitions; a consumer may see the payment before its order
bus.publish(order.id(), order);
bus.publish(payment.id(), payment);
// do: the payment carries its order's key, so one partition orders both
bus.publish(order.id(), order);
bus.publish(payment.orderId(), payment);
```

### G-15.6 Every queue between components is bounded, with an explicit policy when full

**Scope:** everywhere · **From:** P3, P5 · **Checked by:** review, test · **Class:** defect

**Finding:** An unbounded queue or buffer between components this code owns (an executor's work queue included), or a bounded one with no stated policy when full. A UI toolkit's event queue is not a finding, nor is a queue that a thread owning latency feeds without blocking, bounded by coalescing per key or by a stated producer rate.

The policy is one of: block with a timeout, reject with a signal the producer handles, or drop with a counter
(G-14.2).

```java
// don't
private final BlockingQueue<Job> jobs = new LinkedBlockingQueue<>();

void submit(final Job job) {
    jobs.add(job);
}
// do
private final BlockingQueue<Job> jobs = new ArrayBlockingQueue<>(JOBS_CAPACITY);

void submit(final Job job) throws InterruptedException {
    if (!jobs.offer(job, OFFER_TIMEOUT_MILLIS, TimeUnit.MILLISECONDS)) {
        throw new RejectedExecutionException("jobs full [capacity=" + JOBS_CAPACITY + "]");
    }
}
```

### G-15.7 Exclusive actions are fenced, not believed

**Scope:** skip unless shared state across processes · **From:** P3 · **Checked by:** review, test · **Class:** defect

**Finding:** A process that acts as leader, owner or single writer without a fencing token the shared resource checks on every write (a monotonically increasing epoch, term or version), or, on one host, a check-then-act on a shared file without an OS lock (`FileChannel.lock`) held for the whole action. A lease alone does not resolve it.

A paused process (GC, swap, a stopped container) can wake after its lease ended and still write; the resource
rejects writes carrying an older token than the last it accepted. Where the resource cannot check a token, the
action is not exclusive: say so, and make the write idempotent or conditional (a compare-and-set on a version).

```java
// don't
if (Files.notExists(lockFile)) {
    Files.createFile(lockFile);
    migrate();
}
// do: one caller per process; migrate() checks the schema version first
try (final FileChannel channel = FileChannel.open(lockFile, CREATE, WRITE); final FileLock _ = channel.lock()) {
    migrate();
}
```

### G-15.8 Clocks of different nodes do not order events

**Scope:** skip unless shared state across processes · **From:** P2, P3 · **Checked by:** review · **Class:** defect

**Finding:** Wall-clock timestamps from different nodes compared to decide which event came first or which write wins.

Use sequence numbers, version vectors, a hybrid logical clock, or the timestamp of the one node that owns the decision.

```java
// don't
final boolean remoteWins = remote.updatedAtMillis() > local.updatedAtMillis();  // two hosts' clocks
return remoteWins ? remote : local;
// do
final boolean remoteWins = remote.version() > local.version();                  // versions from the one owner
return remoteWins ? remote : local;
```

### G-15.9 Wire and stored formats are versioned and read one version back

**Scope:** skip unless persisted or wire formats · **From:** P5 · **Checked by:** test, review · **Class:** defect

**Finding:** A format with no version, in a field or in the channel that carries it (topic, path, media type); a reader that cannot read the previous version; a new writer whose output the previous version cannot read while both run; or unknown fields dropped silently where they must be kept or rejected.

A rolling upgrade runs two versions at once. A new field is written only after every reader understands it (two
releases: read it, then write it). The test reads the previous version's data with the current reader, and the
current writer's data with the previous reader.

```java
// don't
out.writeLong(entry.key());
out.writeLong(entry.value());
// do
out.writeByte(FORMAT_VERSION);
out.writeLong(entry.key());
out.writeLong(entry.value());
```

### G-15.10 Partial failure is a result

**Scope:** skip unless batch or fan-out calls · **From:** P1, P6 · **Checked by:** review, test · **Class:** defect

**Finding:** A batch or fan-out operation that fails as a whole, or reports success as a whole, when some items
succeeded and some failed.

Return an outcome per item: one failed item neither hides the others' results nor makes the caller redo those that
succeeded.

```java
// don't
for (final Item item : items) {
    store.put(item);                                                   // the first failure hides what was stored
}
// do
final List<Outcome> outcomes = new ArrayList<>(items.size());
for (final Item item : items) {
    outcomes.add(store.tryPut(item));
}
return outcomes;
```

### G-15.11 An enum is never persisted or sent by its ordinal

**Scope:** everywhere · **From:** P3, P5 · **Checked by:** review, test · **Class:** defect

**Finding:** An `ordinal()` written to a file, a database, a wire format or a cache shared across versions, or `values()[i]` used to read one back.

Reordering or inserting a constant changes every ordinal after it. Persist an explicit code (an `int` field or a
name) that a test pins.

```java
// don't
out.writeByte(state.ordinal());
return State.values()[in.readByte()];
// do
out.writeByte(state.code);                                             // a test pins each constant's code
return State.ofCode(in.readByte());
```

### G-15.12 Retries spend a budget, and stop when the peer is failing

**Scope:** skip unless remote calls · **From:** P3, P5 · **Checked by:** review, test · **Class:** defect

**Finding:** A retry policy with no budget or circuit breaker, so a failing peer receives more calls than a healthy one, or a throttling reply retried before its stated delay. (A reconnect is G-15.2.)

Keep retries below a fixed share of calls (a retry budget), or open a circuit after consecutive failures and probe
before closing it; honour a throttling reply's stated delay (`Retry-After`: seconds or an HTTP-date, RFC 9110).

```java
// don't
if (response.statusCode() == 429) {
    Thread.sleep(backoffMillis);
}
// do: the stated delay, or a failure at once when it ends past the caller's deadline
if (response.statusCode() == 429) {
    final long waitMillis = Math.max(backoffMillis, retryAfterMillis(response));   // seconds or an HTTP-date
    if (waitMillis >= TimeUnit.NANOSECONDS.toMillis(deadlineNanos - System.nanoTime())) {
        throw new TimeoutException("throttled past the deadline [waitMillis=" + waitMillis + ']');
    }
    Thread.sleep(waitMillis);
}
```

### G-15.13 Shutdown drains before it closes

**Scope:** skip unless remote calls · **From:** P5, P6 · **Checked by:** review · **Class:** defect

**Finding:** A shutdown that closes connections or pools while requests are in flight, or that waits for them with no deadline.

The order is: report not ready, stop admitting work, finish or hand back the work in flight within a deadline, then
close what is owned (G-7.7, G-4.5). Work not finished by the deadline is reported, not dropped silently.

```java
// don't
workers.shutdownNow();
server.close();
// do
ready = false;                                                         // the health check reports not ready
workers.shutdown();                                                    // admits no new work
if (!workers.awaitTermination(DRAIN_TIMEOUT_MILLIS, TimeUnit.MILLISECONDS)) {
    LOG.log(Level.WARNING, "drain timed out [dropped={0}]", workers.shutdownNow().size());
}
server.close();
```

### G-15.14 Producers and consumers state their delivery semantics

**Scope:** skip unless messaging · **From:** P1 · **Checked by:** review · **Class:** rule

**Finding:** A producer or consumer whose javadoc does not state at-most-once, at-least-once or effectively-once.

The guarantee is the contract its callers and peers build on; unstated, G-15.4 cannot be checked.

```java
// don't
/** Consumes order events. */
void onEvent(OrderEvent event);
// do
/** Consumes order events at least once: a redelivered event is skipped by its id (G-15.4). */
void onEvent(OrderEvent event);
```

---

## 16. Current Java

*Scope:* the JDK 25 baseline; each rule's Scope line decides (G-16.5 and G-16.7 everywhere except hot path, G-16.9
*skip unless* native code, the others everywhere). Preview features need the Apply section's *preview features*
(G-16.10).

### G-16.1 A closed set of cases is a sealed hierarchy, switched over exhaustively

**Scope:** everywhere · **From:** P1, P7 · **Checked by:** build, review · **Class:** rule

**Finding:** A closed set of cases modelled as an open hierarchy, or a chain of `instanceof` tests over it.

A sealed interface with record implementations, matched by an exhaustive `switch`, makes the compiler find every
place a new case must be handled. On a hot path where the dispatch shows in a profile, an `int` tag (G-1.10) is used
instead.

```java
// don't: interface Outcome {}, open; a new case reaches the throw at run time
if (outcome instanceof Done(long offset)) {
    return offset;
}
if (outcome instanceof Retry(Duration after)) {
    return schedule(after);
}
throw new IllegalStateException("unhandled [outcome=" + outcome + "]");
// do: sealed interface Outcome permits Done, Retry {}; a new case fails the build here
return switch (outcome) {
    case Done(long offset) -> offset;
    case Retry(Duration after) -> schedule(after);
};
```

### G-16.2 A type test binds a pattern; no cast follows it

**Scope:** everywhere · **From:** P1, P7 · **Checked by:** review · **Class:** rule

**Finding:** An `instanceof` test followed by a cast of the same value.

A pattern does not match `null`: where the value can be `null`, the code says what happens then.

```java
// don't
if (value instanceof String) {
    return ((String) value).length();
}
// do
if (value instanceof String text) {
    return text.length();
}
```

### G-16.3 A deliberately unused variable is `_`

**Scope:** everywhere · **From:** P1, P7 · **Checked by:** review · **Class:** rule

**Finding:** An unused lambda parameter, catch parameter, pattern binding or loop variable given a name (`ignored`,
`unused`, `e`) instead of `_`.

`_` tells the reader the value is ignored on purpose, and the compiler rejects any later use of it.

```java
// don't
} catch (final NumberFormatException ignored) {
    return fallback;
}
// do
} catch (final NumberFormatException _) {
    return fallback;
}
```

### G-16.4 Virtual threads carry blocking work, one task each; they are never pooled

**Scope:** everywhere · **From:** P3, P7 · **Checked by:** review, measure · **Class:** rule

**Finding:** A platform-thread pool sized to the number of concurrent blocking calls, a pool of virtual threads (an executor that reuses virtual threads for unrelated tasks; a one-thread serial executor that orders the tasks of one resource is not a pool), virtual threads used for CPU-bound work or for file I/O that can block, or `ThreadLocal` caches on code that runs on virtual threads. (Bounding virtual threads against a resource is G-16.13.)

Blocking I/O fan-out (one task per request, connection or file) runs on virtual threads created per task, owned per
G-7.10 and named per G-7.14. CPU-bound work runs on a bounded set of platform threads. Since JDK 24 `synchronized` no
longer pins a virtual thread to its carrier; native frames still do, so a native call that blocks belongs on a
platform thread.

Blocking file I/O (an open, read or write on a file, FIFO or device) holds its carrier, and the scheduler adds none
(measured on Temurin 25), so file I/O that can block runs on platform threads. Code on virtual threads does not use
`ThreadLocal` caches (G-2.4, G-3.3, G-5.1): each task is a new thread, so the cache is filled once per task. Pass the
scratch object explicitly, or keep that work on a platform thread.

```java
// don't
private final ExecutorService fetchers =
        Executors.newFixedThreadPool(200);                      // sized to the blocking calls in flight
// do
private final ExecutorService fetchers =
        Executors.newThreadPerTaskExecutor(Thread.ofVirtual().name("fetch-", 0).factory());
```

### G-16.5 Context passed down a call tree is a `ScopedValue`

**Scope:** everywhere except hot path · **From:** P1, P5, P7 · **Checked by:** review · **Class:** rule

**Finding:** A `ThreadLocal` that is set before a call and cleared after it to pass context (a request id, a principal, a deadline) to code below on the same thread, or a task handed to another thread that reads a scoped value without binding it inside the task.

A `ScopedValue` (final in JDK 25) is bound for the duration of a call; code below can rebind it for its own callees but
cannot change the caller's binding. Only threads forked by `StructuredTaskScope`, a preview API in JDK 25 (G-16.10),
inherit it: a task submitted to an executor sees it unbound, so context that crosses a thread hand-off is captured in
the task and bound again inside it. `get()` on an unbound value throws; `orElse` is used only where an absent value is
a valid state. `ThreadLocal` remains the tool for per-thread scratch objects on platform threads (G-3.3).

```java
// don't
// handle(job) reads REQUEST_ID on the executor's thread, where it is unbound
executor.submit(() -> handle(job));
// do
final RequestId id = REQUEST_ID.get();                          // read on the submitting thread
executor.submit(() -> ScopedValue.where(REQUEST_ID, id).run(() -> handle(job)));
```

### G-16.6 Sequenced collections are read by their ends, not by index arithmetic

**Scope:** everywhere · **From:** P1, P7 · **Checked by:** review · **Class:** rule

**Finding:** In code the change adds, on a `java.util` sequenced collection, `list.get(list.size() - 1)`, `list.get(0)` meant as the first element, or a reversed copy built to iterate backwards, where `getLast()`, `getFirst()` or `reversed()` would do. A project collection follows its own contract (G-1.6).

The method names the intent. `getFirst()` and `getLast()` throw `NoSuchElementException` on an empty collection where `get(0)` throws `IndexOutOfBoundsException`, so existing calls change only where no caller depends on the old exception.

```java
// don't
final Event first = events.get(0);
final Event last = events.get(events.size() - 1);
// do
final Event first = events.getFirst();
final Event last = events.getLast();
```

### G-16.7 Off the hot path, a stream collects with `toList()`

**Scope:** everywhere except hot path · **From:** P1, P7 · **Checked by:** review · **Class:** rule

**Finding:** `collect(Collectors.toList())` or `collect(Collectors.toUnmodifiableList())` whose result does not leave the method and is not modified in it. `toUnmodifiableList()` whose rejection of `null` elements the method relies on, said in a comment, is not a finding.

`Stream.toList()` returns an unmodifiable list and allows `null` elements; `toUnmodifiableList()` rejects them. A list
returned or stored keeps its collector unless every reader is in the change, since a caller that modifies it would
fail at run time.

```java
// don't
final List<String> names = users.stream().map(User::name).collect(Collectors.toList());
return names.contains(wanted);
// do
final List<String> names = users.stream().map(User::name).toList();
return names.contains(wanted);
```

### G-16.8 Constructor arguments are validated before `super(...)`

**Scope:** everywhere · **From:** P1, P7 · **Checked by:** review · **Class:** rule

**Finding:** A static helper method that exists only to validate or compute an argument for `super(...)` or
`this(...)`.

Flexible constructor bodies (final in JDK 25) allow statements before the explicit constructor call that do not read
`this` or call its methods; they may assign the class's own fields that have no initialiser.

```java
// don't
Port(final int number) {
    super(checked(number));
}

private static int checked(final int number) {
    return Objects.checkIndex(number, PORT_COUNT);
}
// do
Port(final int number) {
    Objects.checkIndex(number, PORT_COUNT);
    super(number);
}
```

### G-16.9 Native code is called through the FFM API

**Scope:** skip unless native code · **From:** P5, P7 · **Checked by:** review · **Class:** rule

**Finding:** New JNI code, `sun.misc.Unsafe` memory access, `Arena.global()` without a recorded departure, native memory freed by the GC used per operation (G-4.7), or a launcher that does not pass `--enable-native-access`.

`java.lang.foreign` (final in JDK 22) calls native functions without C glue code; an `Arena` bounds the lifetime of the
memory it allocates (G-4.7).

Every launcher passes `--enable-native-access=<module>` (or `ALL-UNNAMED`): restricted calls warn in JDK 25 and are to
be denied later. The compiler's `restricted` lint reports each one: the binding site carries
`@SuppressWarnings("restricted")` with its reason (G-10.3), never a build-wide exclusion. Confined arenas,
tagged and counted (G-4.7), are the default; a shared arena is long-lived, never one per operation, because closing it
coordinates with every thread.

```java
// don't
@SuppressWarnings("restricted")                                 // JNI glue, shown only as the form to leave
private static void load() {
    System.loadLibrary("pid");                                  // C glue that wraps getpid(2)
}

private static native int getpid();
// do
@SuppressWarnings("restricted")                                 // the launcher passes --enable-native-access
private static final MethodHandle GETPID = Linker.nativeLinker().downcallHandle(
        Linker.nativeLinker().defaultLookup().find("getpid").orElseThrow(),
        FunctionDescriptor.of(ValueLayout.JAVA_INT));
```

### G-16.10 Preview features and module imports need a recorded decision; `var` only after a constructor call or cast

**Scope:** everywhere · **From:** P1, P5 · **Checked by:** build, review · **Class:** rule

**Finding:** A preview feature in a repository whose Apply section does not enable it, an `import module` declaration, or `var` where the right-hand side is not a constructor call without a diamond or a cast. A `var` with no right-hand side (a `for` header, a lambda parameter, a pattern) is reported.

Preview features change between releases and need `--enable-preview` everywhere the code runs. `import module`
(final in JDK 25) hides which types a file uses, against G-10.11. A factory call such as `List.of(...)` does not name
the type, and a diamond (`new ArrayList<>()`) does not name the type arguments, so there the type is written for the
reader.

```java
// don't
final var names = List.of("ada", "grace");
final var seen = new HashSet<>();
// do
final List<String> names = List.of("ada", "grace");
final var seen = new HashSet<String>();
```

### G-16.11 Doc comments use one form per kind of source

**Scope:** everywhere · **From:** P1, P7 · **Checked by:** review · **Class:** rule

**Finding:** Main code mixing `///` and `/** */` doc comments within one repository, or tests not following G-11.7.

Tests follow G-11.7; other test doc comments take either form. A `//` line inside a `///` run detaches the lines
above (`dangling-doc-comments`, G-10.10).

```java
// don't: two forms in one repository's main code
/** Creates the folder when it is missing. */
Store open(Path folder);
/// Returns at once when the store is already closed.
void close();
// do: the form the Apply section's *doc comments* names, everywhere in main code
/** Creates the folder when it is missing. */
Store open(Path folder);
/** Returns at once when the store is already closed. */
void close();
```

### G-16.12 A spin-wait calls `Thread.onSpinWait()`, is bounded, and runs only on platform threads

**Scope:** everywhere · **From:** P3, P7 · **Checked by:** review · **Class:** rule

**Finding:** A busy-wait loop without `Thread.onSpinWait()`, without a bound after which it parks (G-7.6), or on a virtual thread.

`Thread.onSpinWait()` gives the CPU its spin hint (`pause` on x86), lowering power and freeing the core. A spinning
virtual thread holds its carrier, starving the others scheduled there.

```java
// don't
while (!ready) {
    // spins at full speed, for as long as the writer takes
}
// do
for (int spins = 0; !ready; spins++) {
    if (spins < MAX_SPINS) {
        Thread.onSpinWait();
    } else {
        LockSupport.parkNanos(PARK_NANOS);
    }
}
```

### G-16.13 Virtual threads against one resource are bounded before they are created, and every permit is released

**Scope:** everywhere · **From:** P3, P5 · **Checked by:** review, test · **Class:** defect

**Finding:** Virtual threads started per task with no bound, taken before the task is created, on how many are in flight against one resource; or a permit acquired without a `try`/`finally` that releases it on every path, failure and cancellation included.

A semaphore acquired inside each task bounds the tasks that hold the resource, not the tasks that exist: under
overload, millions of virtual threads can wait for a permit and exhaust the heap. Acquire (with a timeout) before
creating the task, or admit at the edge (G-15.6); size the bound from the resource's limit; make the bound and its
usage visible (G-14.2). A permit that a failing task keeps is lost.

```java
// don't
fetchers.execute(() -> {
    permits.acquireUninterruptibly();                           // every waiting task already exists
    try {
        fetch(request);
    } finally {
        permits.release();
    }
});
// do
if (!permits.tryAcquire(admitTimeoutMillis, TimeUnit.MILLISECONDS)) {
    throw Rejected.overloaded("downstream");                    // admission refused: the caller sees it
}
try {
    fetchers.execute(() -> fetchThenRelease(request));          // releases its permit in a finally
} catch (final RuntimeException | Error e) {
    permits.release();                                          // the task never started
    throw e;
}
```

