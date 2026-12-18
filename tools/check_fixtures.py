#!/usr/bin/env python3
"""Runs Checkstyle with `config/checkstyle/checkstyle.xml` on the fixtures and compares its findings with the expected.

usage: check_fixtures.py --jar PATH [--java PATH] [--root DIR]

Each folder under `tools/checkstyle-fixtures/` of the repository root (`--root`, default the parent of this script's
folder) is one Checkstyle run over its `*.java` files, with the properties of its `checkstyle.properties` when it has
one, else none, so that the config's defaults apply. Its `expected.txt` lists every finding of the run, one per line as
`<file>:<line>[:<column>]: <message> [<check>]`, sorted by file and position; a conforming file has no line.

Exit 0 when every folder's findings equal its `expected.txt`, each line counted as often as it occurs; 1 on any
difference, printed to stderr under the folder's name, a missing finding as `- <line>` and an unexpected one as
`+ <line>`; 2 on a usage error, when the fixtures folder is missing or holds no folder, or when Checkstyle does not
finish its audit: no `Audit done.` line, or an exit code other than its count of errors (Checkstyle prints
`Audit done.` and then exits 254 when it cannot parse a file). The count of folders and failures goes to stdout.
Writes nothing.
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from collections import Counter
from collections.abc import Sequence
from pathlib import Path

DEFAULT_ROOT = Path(__file__).resolve().parent.parent
CONFIG = Path("config") / "checkstyle" / "checkstyle.xml"
FIXTURES = Path("tools") / "checkstyle-fixtures"
PROPERTIES = "checkstyle.properties"
EXPECTED = "expected.txt"
FINDING = re.compile(r"^\[(?:ERROR|WARN|INFO)\] (.+?\.java):(\d+)(?::(\d+))?: (.*)$")
AUDIT_DONE = "Audit done."
# Checkstyle exits with its count of these lines when the audit finishes
ERROR_PREFIX = "[ERROR] "
# a run over the fixtures takes about 2 s; this bounds a hung JVM, not a slow one
RUN_TIMEOUT_SECONDS = 300


class CheckstyleError(Exception):
    """Checkstyle did not finish its audit: a configuration it cannot load or a file it cannot parse."""


def position(finding: str) -> tuple[str, int, int, str]:
    """The sort key of a finding line: file, line, column (0 when absent), then the text."""
    name, line, rest = finding.split(":", 2)
    column, _, text = rest.partition(":")
    return (name, int(line), int(column), text) if column.isdigit() else (name, int(line), 0, rest)


def findings(output: str) -> list[str]:
    """The finding lines of Checkstyle's plain output, each path cut to its file name, sorted by position."""
    found = [f"{Path(m[1]).name}:{m[2]}{f':{m[3]}' if m[3] else ''}: {m[4]}"
             for line in output.splitlines() if (m := FINDING.match(line))]
    return sorted(found, key=position)


def run_checkstyle(java: str, jar: Path, config: Path, folder: Path) -> list[str]:
    """The findings of one Checkstyle run over the folder's Java files; raises CheckstyleError when it fails."""
    command = [java, "-jar", str(jar), "-c", str(config)]
    properties = folder / PROPERTIES
    if properties.exists():
        command += ["-p", str(properties)]
    command += [str(path) for path in sorted(folder.glob("*.java"))]
    try:
        done = subprocess.run(command, capture_output=True, text=True, encoding="utf-8", errors="replace",
                              check=False, timeout=RUN_TIMEOUT_SECONDS)
    except (OSError, subprocess.TimeoutExpired) as error:
        raise CheckstyleError(f"{folder.name}: cannot run Checkstyle [error={error}]") from error
    errors = sum(line.startswith(ERROR_PREFIX) for line in done.stdout.splitlines())
    if AUDIT_DONE not in done.stdout or done.returncode != errors:
        tail = (done.stderr.strip().splitlines() or ["no output"])[-1]
        raise CheckstyleError(f"{folder.name}: Checkstyle did not finish"
                              f" [exit={done.returncode}, errors={errors}, last={tail}]")
    return findings(done.stdout)


def compare(folder: Path, actual: Sequence[str]) -> list[str]:
    """The difference between the folder's expected findings and `actual`, as `- `/`+ ` lines; empty when equal.

    A line expected or found more than once counts as often as it occurs.
    """
    expected_path = folder / EXPECTED
    if not expected_path.exists():
        return [f"no {EXPECTED}"] + [f"+ {line}" for line in actual]
    expected = [line for line in expected_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    wanted, got = Counter(expected), Counter(actual)
    missing = [f"- {line}" for line in (wanted - got).elements()]
    return missing + [f"+ {line}" for line in (got - wanted).elements()]


def main(argv: Sequence[str] | None = None) -> int:
    """Runs every fixture folder and compares its findings. Returns the exit code."""
    parser = argparse.ArgumentParser(description="Run Checkstyle on the fixtures and compare with expected.txt.")
    parser.add_argument("--jar", type=Path, required=True, help="the Checkstyle all-in-one jar to run")
    parser.add_argument("--java", default="java", help="the java launcher (default: java on the PATH)")
    parser.add_argument("--root", type=Path, default=DEFAULT_ROOT,
                        help="the repository root holding config/ and tools/ (default: the parent of tools/)")
    args = parser.parse_args(argv)
    if not args.jar.is_file():
        print(f"check_fixtures: no Checkstyle jar [path={args.jar}]", file=sys.stderr)
        return 2
    fixtures = args.root / FIXTURES
    folders = sorted(path for path in fixtures.iterdir() if path.is_dir()) if fixtures.is_dir() else []
    if not folders:
        print(f"check_fixtures: no fixture folder [path={fixtures}]", file=sys.stderr)
        return 2
    failures = 0
    for folder in folders:
        try:
            difference = compare(folder, run_checkstyle(args.java, args.jar, args.root / CONFIG, folder))
        except CheckstyleError as error:
            print(f"check_fixtures: {error}", file=sys.stderr)
            return 2
        if difference:
            failures += 1
            print(f"{FIXTURES / folder.name}:", *difference, sep="\n  ", file=sys.stderr)
    print(f"{len(folders)} fixture folders, {failures} failure(s)")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
