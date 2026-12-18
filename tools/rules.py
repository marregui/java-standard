#!/usr/bin/env python3
"""Checks STANDARD.md and writes RULES.md, the one-table index agents load first.

usage: rules.py [--root DIR]           check STANDARD.md, then write RULES.md
       rules.py [--root DIR] --check   check STANDARD.md and that RULES.md is up to date; write nothing

Reads `STANDARD.md`, `CHANGELOG.md` and `tools/released-ids.txt` under the repository root (`--root`, default the
parent of this script's folder); writes `RULES.md` there unless `--check` is given or a check fails. Besides each rule
block's format, it checks that the newest `## ` heading of `CHANGELOG.md` (the first one other than exactly
`## Unreleased`) is a release heading `## X.Y.Z (YYYY-MM-DD)`, that the version line `Version X.Y.Z, YYYY-MM-DD` names
that release, and that every rule ID is in `tools/released-ids.txt`.

Exit 0 when every check passes; 1 when one fails, every failure printed to stderr as `STANDARD.md:<line>: <what>`
(or `RULES.md: <what>`, `CHANGELOG.md: <what>`); 2 on a usage error. The count of rules and failures goes to stdout.
"""
from __future__ import annotations

import argparse
import bisect
import re
import sys
from collections.abc import Sequence
from dataclasses import dataclass, replace
from itertools import pairwise
from pathlib import Path
from typing import NamedTuple

DEFAULT_ROOT = Path(__file__).resolve().parent.parent

HEADING = re.compile(r"^### G-(\d+)\.(\d+) (\S.*)$")
# any heading that names a rule ID; one that HEADING does not match is a rule at the wrong level or malformed
RULE_LIKE = re.compile(r"^#{1,6}\s*G-\d+\.\d+")
META = re.compile(r"^\*\*Scope:\*\* (.+?) · \*\*From:\*\* (.+?) · \*\*Checked by:\*\* (.+?) · \*\*Class:\*\* (.+)$")
SCOPE_LINE = "**Scope:**"
VERSION = re.compile(r"^Version (\d+\.\d+\.\d+), (\d{4}-\d{2}-\d{2})\b")
RELEASE = re.compile(r"^## (\d+\.\d+\.\d+) \((\d{4}-\d{2}-\d{2})\)$")
CHANGELOG_HEADING = "## "
UNRELEASED = "## Unreleased"
CONDITION_ROW = re.compile(r"^\| ([^|*]+?) \| ")
CONDITION_TABLE = "| Condition (*skip unless*)"
FINDING = "**Finding:** "
SCOPES = frozenset({"everywhere", "everywhere except hot path", "hot path"})
CLASSES = frozenset({"defect", "rule"})
PRINCIPLES = frozenset(f"P{n}" for n in range(1, 8))
CHECKS = frozenset({"build", "test", "measure", "review"})
# a rule's Scope line sits within this many lines after its heading
META_REACH = 11


@dataclass(frozen=True, slots=True)
class Rule:
    """One rule block of the standard: its heading, where it is, and its Scope line and Finding.

    `line` is the heading's line number and `end` the block's last non-blank line, both 1-based.
    """

    rule_id: str
    key: tuple[int, int]
    title: str
    line: int
    end: int
    scope: str = ""
    principles: str = ""
    checks: str = ""
    klass: str = ""
    finding: str = ""


def conditions(lines: Sequence[str]) -> set[str] | None:
    """The skip-unless conditions defined by the table under "How to read a rule"; None without the table."""
    start = next((i for i, line in enumerate(lines) if line.startswith(CONDITION_TABLE)), None)
    if start is None:
        return None
    found = set()
    for line in lines[start + 2:]:
        match = CONDITION_ROW.match(line)
        if not match:
            break
        found.update(c.strip() for c in match[1].split(","))
    return found


def unfenced(lines: Sequence[str]) -> list[int]:
    """The 0-based indexes of the lines outside fenced code; the fence lines themselves are left out."""
    indexes: list[int] = []
    fenced = False
    for i, line in enumerate(lines):
        if line.startswith("```"):
            fenced = not fenced
        elif not fenced:
            indexes.append(i)
    return indexes


def block_end(lines: Sequence[str], breaks: Sequence[int], heading: int) -> int:
    """The 1-based last non-blank line of the block that starts at 0-based `heading` and runs to the next break."""
    at = bisect.bisect_right(breaks, heading)
    end = breaks[at] if at < len(breaks) else len(lines)
    while end - 1 > heading and not lines[end - 1].strip():
        end -= 1
    return end


def parse(lines: Sequence[str]) -> tuple[list[Rule], list[str]]:
    """The rule blocks of the standard, outside fenced code, and every format failure found."""
    rules: list[Rule] = []
    failures: list[str] = []
    table = conditions(lines)
    if table is None:
        failures.append(f"STANDARD.md: no condition table (a line starting '{CONDITION_TABLE}')")
    allowed = SCOPES | {f"skip unless {c}" for c in table or ()}
    outside = unfenced(lines)
    # a rule block ends at the next heading of any level or at a section's `---` rule
    breaks = [i for i in outside if lines[i].startswith("#") or lines[i] == "---"]
    for i in outside:
        line = lines[i]
        heading = HEADING.match(line)
        if not heading:
            if RULE_LIKE.match(line):
                failures.append(f"STANDARD.md:{i + 1}: rule heading not at level 3 as '### G-<section>.<n> <title>'")
            continue
        end = block_end(lines, breaks, i)
        rule = Rule(f"G-{heading[1]}.{heading[2]}", (int(heading[1]), int(heading[2])), heading[3], i + 1, end)
        nonblank = [n for n in lines[i + 1:i + 1 + META_REACH] if n.strip()]
        if nonblank and "Withdrawn in" in nonblank[0]:
            if any(n.startswith(SCOPE_LINE) for n in lines[i + 1:end]):
                failures.append(f"STANDARD.md:{i + 1}: {rule.rule_id} is withdrawn but still has a Scope line")
            rules.append(replace(rule, scope="withdrawn", finding=nonblank[0].strip("*_ ")))
            continue
        meta = META.match(nonblank[0]) if nonblank else None
        if not meta:
            failures.append(f"STANDARD.md:{i + 1}: {rule.rule_id} has no Scope · From · Checked by · Class line")
            continue
        scope, principles, checks, klass = meta[1], meta[2], meta[3], meta[4]
        if klass not in CLASSES:
            failures.append(f"STANDARD.md:{i + 1}: {rule.rule_id} has an unknown class '{klass}'")
        if scope not in allowed:
            failures.append(f"STANDARD.md:{i + 1}: {rule.rule_id} has an unknown scope '{scope}'")
        if not {p.strip() for p in principles.split(",")} <= PRINCIPLES:
            failures.append(f"STANDARD.md:{i + 1}: {rule.rule_id} names an unknown principle in '{principles}'")
        if not {c.strip() for c in checks.split(",")} <= CHECKS:
            failures.append(f"STANDARD.md:{i + 1}: {rule.rule_id} has an unknown check in '{checks}'")
        start = lines.index(nonblank[1], i + 1) if len(nonblank) > 1 else -1
        if start < 0 or not lines[start].startswith(FINDING):
            failures.append(f"STANDARD.md:{i + 1}: {rule.rule_id} has no Finding line after its Scope line")
            continue
        finding: list[str] = []
        for text in lines[start:]:
            if not text.strip():
                break
            finding.append(text.strip())
        text = " ".join(finding)[len(FINDING):].strip()
        if not text:
            failures.append(f"STANDARD.md:{start + 1}: {rule.rule_id} has an empty Finding line")
        rules.append(replace(rule, scope=scope, principles=principles, checks=checks, klass=klass, finding=text))
    return rules, failures


def check(rules: Sequence[Rule], released: Sequence[str]) -> list[str]:
    """IDs unique, in order, every one released, and every released ID still present."""
    failures: list[str] = []
    seen: dict[str, int] = {}
    known = frozenset(released)
    for rule in rules:
        if rule.rule_id in seen:
            failures.append(f"STANDARD.md:{rule.line}: {rule.rule_id} also at line {seen[rule.rule_id]}")
        seen[rule.rule_id] = rule.line
        if rule.rule_id not in known:
            failures.append(f"STANDARD.md:{rule.line}: {rule.rule_id} is not in tools/released-ids.txt;"
                            " add it in the same change")
    for prev, rule in pairwise(rules):
        if rule.key <= prev.key:
            failures.append(f"STANDARD.md:{rule.line}: {rule.rule_id} comes after {prev.rule_id}")
    failures.extend(f"STANDARD.md: released rule {rid} is missing; withdraw it, never remove it"
                    for rid in released if rid not in seen)
    return failures


class Release(NamedTuple):
    """A release named on one line of a file: the 1-based line, the version `X.Y.Z` and the date `YYYY-MM-DD`."""

    line: int
    version: str
    date: str


def release_of(lines: Sequence[str], pattern: re.Pattern[str]) -> Release | None:
    """The release on the first line `pattern` matches, its groups 1 and 2 the version and date; None when none does."""
    return next((Release(n, m[1], m[2]) for n, line in enumerate(lines, 1) if (m := pattern.match(line))), None)


def check_release(lines: Sequence[str], changelog: Sequence[str]) -> list[str]:
    """The version line exists, the newest CHANGELOG.md heading is a release heading, and the two name the same
    version and date. The newest heading is the first `## ` line other than exactly `## Unreleased`."""
    standard = release_of(lines, VERSION)
    heading = next(((n, line) for n, line in enumerate(changelog, 1)
                    if line.startswith(CHANGELOG_HEADING) and line != UNRELEASED), None)
    failures: list[str] = []
    if standard is None:
        failures.append("STANDARD.md: no version line 'Version X.Y.Z, YYYY-MM-DD'")
    newest = None
    if heading is None:
        failures.append("CHANGELOG.md: no release heading '## X.Y.Z (YYYY-MM-DD)'")
    else:
        number, text = heading
        newest = release_of([text], RELEASE)
        if newest is None:
            failures.append(f"CHANGELOG.md:{number}: newest heading is not '## X.Y.Z (YYYY-MM-DD)'"
                            f" or '{UNRELEASED}' [heading={text}]")
        else:
            newest = newest._replace(line=number)
    if standard and newest and (standard.version, standard.date) != (newest.version, newest.date):
        failures.append(f"STANDARD.md:{standard.line}: version line names {standard.version}, {standard.date};"
                        f" CHANGELOG.md:{newest.line} names {newest.version}, {newest.date}")
    return failures


def version_of(lines: Sequence[str]) -> str:
    """The release the version line names, `v2.0.4` for `Version 2.0.4, 2026-11-02`; empty without one."""
    release = release_of(lines, VERSION)
    return f"v{release.version}" if release else ""


def render(rules: Sequence[Rule], version: str) -> str:
    """RULES.md: one row per rule, in the standard's order, with the lines of its block in the standard."""
    out = [
        "# Rules index",
        "",
        f"Generated from [`STANDARD.md`](STANDARD.md) {version} by `tools/rules.py`; do not edit by hand. One row per",
        "rule. Read the rule's block in the standard before applying it or reporting a finding against it: *Lines* is",
        "the block's first and last line in `STANDARD.md`, so a reader opens only that block.",
        "",
        "| ID | Rule | Scope | Class | Checked by | Finding | Lines |",
        "|---|---|---|---|---|---|---|",
    ]
    for rule in rules:
        cells = [rule.rule_id, rule.title, rule.scope, rule.klass, rule.checks, rule.finding, f"{rule.line}-{rule.end}"]
        out.append("| " + " | ".join(c.replace("|", "\\|") for c in cells) + " |")
    return "\n".join(out) + "\n"


def main(argv: Sequence[str] | None = None) -> int:
    """Checks the standard under the root; writes its index, or with `--check` compares it. Returns the exit code."""
    parser = argparse.ArgumentParser(description="Check STANDARD.md and write RULES.md, its one-table index.")
    parser.add_argument("--check", action="store_true", help="also check RULES.md is up to date; write nothing")
    parser.add_argument("--root", type=Path, default=DEFAULT_ROOT,
                        help="the repository root holding STANDARD.md (default: the parent of tools/)")
    args = parser.parse_args(argv)
    index = args.root / "RULES.md"
    lines = (args.root / "STANDARD.md").read_text(encoding="utf-8").splitlines()
    released = (args.root / "tools" / "released-ids.txt").read_text(encoding="utf-8").split()
    changelog_path = args.root / "CHANGELOG.md"
    changelog = changelog_path.read_text(encoding="utf-8").splitlines() if changelog_path.exists() else []
    rules, failures = parse(lines)
    failures += check(rules, released)
    failures += check_release(lines, changelog)
    text = render(rules, version_of(lines))
    if args.check:
        if not index.exists() or index.read_text(encoding="utf-8") != text:
            failures.append("RULES.md: out of date; run tools/rules.py")
    elif not failures:
        index.write_text(text, encoding="utf-8")
    for failure in failures:
        print(failure, file=sys.stderr)
    print(f"{len(rules)} rules, {len(failures)} failure(s)")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
