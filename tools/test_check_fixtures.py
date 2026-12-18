#!/usr/bin/env python3
"""Tests of check_fixtures.py with a stand-in for the java launcher that prints canned Checkstyle output and exits
with a chosen code, over fixture folders written to temporary repository roots.

usage: python3 -I tools/test_check_fixtures.py   (exit 0 when every test passes, 1 otherwise)
"""
from __future__ import annotations

import contextlib
import importlib.util
import io
import shlex
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location("check_fixtures", HERE / "check_fixtures.py")
check_fixtures = importlib.util.module_from_spec(SPEC)
sys.modules["check_fixtures"] = check_fixtures
SPEC.loader.exec_module(check_fixtures)

AUDIT = """Starting audit...
[ERROR] /src/case/A.java:10:5: Late. [Check]
[ERROR] /src/case/A.java:9: Early. [LineLength]
Audit done.
Checkstyle ends with 2 errors.
"""

EXPECTED = "A.java:9: Early. [LineLength]\nA.java:10:5: Late. [Check]\n"


class CheckFixturesTest(unittest.TestCase):
    """check_fixtures.main: runs each fixture folder through the java launcher and compares it with expected.txt."""

    def root(self) -> Path:
        """An empty temporary repository root, removed after the test."""
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        return Path(tmp.name)

    def run_root(self, root: Path, output: str, exit_code: int | None = None,
                 jar: bool = True) -> tuple[int, str, str]:
        """The exit code, stdout and stderr of a run over `root`, with a java launcher that prints `output` in
        Checkstyle's place and exits with `exit_code`, by default the count of its `[ERROR] ` lines as Checkstyle
        does."""
        if exit_code is None:
            exit_code = sum(line.startswith("[ERROR] ") for line in output.splitlines())
        java = root / "java"
        java.write_text(f"#!/bin/sh\nprintf '%s' {shlex.quote(output)}\nexit {exit_code}\n", encoding="utf-8")
        java.chmod(0o755)
        if jar:
            (root / "checkstyle.jar").write_bytes(b"")
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = check_fixtures.main(["--jar", str(root / "checkstyle.jar"), "--java", str(java),
                                        "--root", str(root)])
        return code, out.getvalue(), err.getvalue()

    def run_case(self, output: str, expected: str | None, exit_code: int | None = None,
                 jar: bool = True) -> tuple[int, str, str]:
        """The run over one fixture folder `case` that expects `expected` (no expected.txt when None)."""
        root = self.root()
        case = root / "tools" / "checkstyle-fixtures" / "case"
        case.mkdir(parents=True)
        (case / "A.java").write_text("final class A {\n}\n", encoding="utf-8")
        if expected is not None:
            (case / "expected.txt").write_text(expected, encoding="utf-8")
        return self.run_root(root, output, exit_code, jar)

    def test_passes_when_the_findings_equal_the_expected_ones(self) -> None:
        code, out, err = self.run_case(AUDIT, EXPECTED)
        self.assertEqual((code, out, err), (0, "1 fixture folders, 0 failure(s)\n", ""))

    def test_reports_each_missing_and_unexpected_finding(self) -> None:
        code, out, err = self.run_case(AUDIT, "A.java:9: Early. [LineLength]\nA.java:11: Gone. [Check]\n")
        self.assertEqual(code, 1)
        self.assertEqual(out, "1 fixture folders, 1 failure(s)\n")
        self.assertEqual(err, "tools/checkstyle-fixtures/case:\n  - A.java:11: Gone. [Check]\n"
                              "  + A.java:10:5: Late. [Check]\n")

    def test_counts_each_line_as_often_as_it_occurs(self) -> None:
        twice = AUDIT.replace("Audit done.", "[ERROR] /src/case/A.java:9: Early. [LineLength]\nAudit done.")
        cases = [
            ("an expected line listed twice", AUDIT, EXPECTED + "A.java:9: Early. [LineLength]\n",
             "  - A.java:9: Early. [LineLength]\n"),
            ("a finding reported twice", twice, EXPECTED, "  + A.java:9: Early. [LineLength]\n"),
        ]
        for name, output, expected, difference in cases:
            with self.subTest(name):
                code, out, err = self.run_case(output, expected)
                self.assertEqual((code, out), (1, "1 fixture folders, 1 failure(s)\n"))
                self.assertEqual(err, "tools/checkstyle-fixtures/case:\n" + difference)

    def test_a_folder_without_expected_findings_fails(self) -> None:
        code, _, err = self.run_case(AUDIT, None)
        self.assertEqual(code, 1)
        self.assertIn("  no expected.txt\n", err)

    def test_a_run_that_does_not_finish_its_audit_is_an_environment_error(self) -> None:
        cases = [
            ("no Audit done line", "Starting audit...\n", None, "exit=0, errors=0"),
            ("Audit done, then a crash", "Starting audit...\nAudit done.\n", 254, "exit=254, errors=0"),
            ("exit code other than the error count", AUDIT, 1, "exit=1, errors=2"),
        ]
        for name, output, exit_code, detail in cases:
            with self.subTest(name):
                code, out, err = self.run_case(output, "", exit_code)
                self.assertEqual((code, out), (2, ""))
                self.assertIn(f"check_fixtures: case: Checkstyle did not finish [{detail}, last=", err)

    def test_a_missing_or_empty_fixtures_folder_is_an_environment_error(self) -> None:
        cases = [
            ("missing", False),
            ("empty", True),
        ]
        for name, create in cases:
            with self.subTest(name):
                root = self.root()
                if create:
                    (root / "tools" / "checkstyle-fixtures").mkdir(parents=True)
                code, out, err = self.run_root(root, AUDIT)
                self.assertEqual((code, out), (2, ""))
                self.assertIn("check_fixtures: no fixture folder [path=", err)

    def test_a_missing_jar_is_a_usage_error(self) -> None:
        code, _, err = self.run_case(AUDIT, "", jar=False)
        self.assertEqual(code, 2)
        self.assertIn("check_fixtures: no Checkstyle jar", err)


if __name__ == "__main__":
    unittest.main()
