#!/usr/bin/env python3
"""Tests of rules.py on small standards written to temporary repository roots.

usage: python3 -I tools/test_rules.py   (exit 0 when every test passes, 1 otherwise)
"""
from __future__ import annotations

import contextlib
import importlib.util
import io
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location("rules", HERE / "rules.py")
rules = importlib.util.module_from_spec(SPEC)
sys.modules["rules"] = rules
SPEC.loader.exec_module(rules)

HEAD = """# Standard

Version 9.9.1, 2026-11-03

| Condition (*skip unless*) | Meaning |
|---|---|
| native memory, native code | the code holds memory outside the heap |

"""

FIRST = """### G-1.1 First rule

**Scope:** everywhere · **From:** P1 · **Checked by:** build · **Class:** rule

**Finding:** A thing that
wraps onto a second line.
"""

SECOND = """### G-1.2 Second rule

**Scope:** skip unless native code · **From:** P2, P3 · **Checked by:** review, test · **Class:** defect

**Finding:** A cell with a | pipe.
"""

WITHDRAWN = """### G-1.3 Gone rule

*Withdrawn in 2.0.0: merged into G-1.1.*
"""

FENCED = """```markdown
### G-0.1 An example heading inside fenced code
```
"""

CHANGELOG = """# Changelog

## 9.9.1 (2026-11-03)

- A change.

## 9.9.0 (2026-10-01)
"""


class RulesTest(unittest.TestCase):
    """rules.main: checks a standard, writes its index, and compares it with --check."""

    def root(self, standard: str, released: str = "G-1.1\n", changelog: str | None = CHANGELOG) -> Path:
        """A repository root holding `standard` as STANDARD.md, `released` as the released IDs and `changelog`
        as CHANGELOG.md, or no CHANGELOG.md when it is None."""
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        (root / "tools").mkdir()
        (root / "STANDARD.md").write_text(standard, encoding="utf-8")
        (root / "tools" / "released-ids.txt").write_text(released, encoding="utf-8")
        if changelog is not None:
            (root / "CHANGELOG.md").write_text(changelog, encoding="utf-8")
        return root

    def run_main(self, *argv: str) -> tuple[int, str, str]:
        """The exit code, stdout and stderr of one run."""
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = rules.main(list(argv))
        return code, out.getvalue(), err.getvalue()

    def test_writes_one_row_per_rule_and_then_checks_clean(self) -> None:
        root = self.root(HEAD + FENCED + FIRST + "\n" + SECOND + "\n" + WITHDRAWN, "G-1.1 G-1.2 G-1.3\n")

        code, out, err = self.run_main("--root", str(root))
        self.assertEqual((code, err), (0, ""))
        self.assertEqual(out, "3 rules, 0 failure(s)\n")
        index = (root / "RULES.md").read_text(encoding="utf-8")
        self.assertIn("[`STANDARD.md`](STANDARD.md) v9.9.1 by", index)
        rows = [line for line in index.splitlines() if line.startswith("| G-")]
        self.assertEqual(rows, [
            "| G-1.1 | First rule | everywhere | rule | build | A thing that wraps onto a second line. | 12-17 |",
            "| G-1.2 | Second rule | skip unless native code | defect | review, test | A cell with a \\| pipe."
            " | 19-23 |",
            "| G-1.3 | Gone rule | withdrawn |  |  | Withdrawn in 2.0.0: merged into G-1.1. | 25-27 |",
        ])
        self.assertEqual(self.run_main("--root", str(root), "--check")[0], 0)

    def test_lines_column_ends_a_block_at_the_next_heading_or_section_rule(self) -> None:
        standard = HEAD + FIRST + "\n```text\n# not a heading\n```\n\n---\n\n## 2. Next\n\n" + SECOND + "\n\n"
        root = self.root(standard, "G-1.1 G-1.2\n")

        self.assertEqual(self.run_main("--root", str(root))[0], 0)
        index = (root / "RULES.md").read_text(encoding="utf-8")
        self.assertIn("*Lines* is\nthe block's first and last line in `STANDARD.md`", index)
        self.assertEqual([line.rsplit("|", 2)[1].strip() for line in index.splitlines() if line.startswith("| G-")],
                         ["9-18", "24-28"])

    def test_lines_column_ends_a_block_at_a_level_2_heading_with_no_section_rule_before_it(self) -> None:
        root = self.root(HEAD + FIRST + "\n## 2. Next\n\n" + SECOND, "G-1.1 G-1.2\n")

        self.assertEqual(self.run_main("--root", str(root))[0], 0)
        index = (root / "RULES.md").read_text(encoding="utf-8")
        self.assertEqual([line.rsplit("|", 2)[1].strip() for line in index.splitlines() if line.startswith("| G-")],
                         ["9-14", "18-22"])

    def test_version_line_must_name_the_newest_changelog_release(self) -> None:
        cases = [
            ("no version line", HEAD.replace("Version 9.9.1, 2026-11-03\n", ""), CHANGELOG,
             "STANDARD.md: no version line 'Version X.Y.Z, YYYY-MM-DD'"),
            ("other version", HEAD.replace("9.9.1", "9.9.2"), CHANGELOG,
             "STANDARD.md:3: version line names 9.9.2, 2026-11-03; CHANGELOG.md:3 names 9.9.1, 2026-11-03"),
            ("other date", HEAD.replace("2026-11-03", "2026-11-04"), CHANGELOG,
             "STANDARD.md:3: version line names 9.9.1, 2026-11-04; CHANGELOG.md:3 names 9.9.1, 2026-11-03"),
            ("no changelog", HEAD, None, "CHANGELOG.md: no release heading '## X.Y.Z (YYYY-MM-DD)'"),
            ("no release heading", HEAD, "# Changelog\n\n## Unreleased\n",
             "CHANGELOG.md: no release heading '## X.Y.Z (YYYY-MM-DD)'"),
            ("newest heading malformed", HEAD,
             CHANGELOG.replace("# Changelog\n", "# Changelog\n\n## 9.9.2 - 2026-12-01\n"),
             "CHANGELOG.md:3: newest heading is not '## X.Y.Z (YYYY-MM-DD)' or '## Unreleased'"
             " [heading=## 9.9.2 - 2026-12-01]"),
            ("newest heading malformed after Unreleased", HEAD,
             CHANGELOG.replace("# Changelog\n", "# Changelog\n\n## Unreleased\n\n## v9.9.2 (2026-12-01)\n"),
             "CHANGELOG.md:5: newest heading is not '## X.Y.Z (YYYY-MM-DD)' or '## Unreleased'"
             " [heading=## v9.9.2 (2026-12-01)]"),
        ]
        for name, head, changelog, failure in cases:
            with self.subTest(name):
                root = self.root(head + FIRST, changelog=changelog)
                code, _, err = self.run_main("--root", str(root), "--check")
                self.assertEqual(code, 1)
                self.assertIn(failure + "\n", err)

    def test_an_unreleased_heading_above_the_newest_release_is_skipped(self) -> None:
        root = self.root(HEAD + FIRST, changelog=CHANGELOG.replace("# Changelog\n", "# Changelog\n\n## Unreleased\n"))

        self.assertEqual(self.run_main("--root", str(root)), (0, "1 rules, 0 failure(s)\n", ""))

    def test_check_reports_a_stale_index_and_writes_nothing(self) -> None:
        root = self.root(HEAD + FIRST)
        (root / "RULES.md").write_text("stale\n", encoding="utf-8")

        code, _, err = self.run_main("--root", str(root), "--check")
        self.assertEqual(code, 1)
        self.assertEqual(err, "RULES.md: out of date; run tools/rules.py\n")
        self.assertEqual((root / "RULES.md").read_text(encoding="utf-8"), "stale\n")

    def test_each_broken_standard_fails_with_its_line_and_writes_no_index(self) -> None:
        cases = [
            ("duplicate id", HEAD + FIRST + "\n" + FIRST, "G-1.1",
             "STANDARD.md:16: G-1.1 also at line 9"),
            ("out of order", HEAD + SECOND + "\n" + FIRST, "",
             "STANDARD.md:15: G-1.1 comes after G-1.2"),
            ("released id missing", HEAD + FIRST, "G-1.1 G-1.9",
             "STANDARD.md: released rule G-1.9 is missing; withdraw it, never remove it"),
            ("unknown class", HEAD + FIRST.replace("**Class:** rule", "**Class:** hint"), "G-1.1",
             "STANDARD.md:9: G-1.1 has an unknown class 'hint'"),
            ("unknown scope", HEAD + FIRST.replace("everywhere", "skip unless tuesday"), "G-1.1",
             "STANDARD.md:9: G-1.1 has an unknown scope 'skip unless tuesday'"),
            ("unknown principle", HEAD + FIRST.replace("**From:** P1", "**From:** P1, P8"), "G-1.1",
             "STANDARD.md:9: G-1.1 names an unknown principle in 'P1, P8'"),
            ("unknown check", HEAD + FIRST.replace("**Checked by:** build", "**Checked by:** build, hope"), "G-1.1",
             "STANDARD.md:9: G-1.1 has an unknown check in 'build, hope'"),
            ("no Scope line", HEAD + "### G-1.1 First rule\n\nJust prose.\n", "G-1.1",
             "STANDARD.md:9: G-1.1 has no Scope · From · Checked by · Class line"),
            ("no Finding line", HEAD + FIRST.replace("**Finding:** ", "Found: "), "G-1.1",
             "STANDARD.md:9: G-1.1 has no Finding line after its Scope line"),
            ("empty Finding", HEAD + FIRST.replace("A thing that\nwraps onto a second line.", ""), "G-1.1",
             "STANDARD.md:13: G-1.1 has an empty Finding line"),
            ("rule heading at level 4", HEAD + FIRST.replace("### G-1.1", "#### G-1.1"), "G-1.1",
             "STANDARD.md:9: rule heading not at level 3 as '### G-<section>.<n> <title>'"),
            ("rule heading without its space", HEAD + FIRST.replace("### G-1.1", "###G-1.1"), "G-1.1",
             "STANDARD.md:9: rule heading not at level 3 as '### G-<section>.<n> <title>'"),
            ("withdrawn with a Scope line",
             HEAD + FIRST.replace("\n**Scope:**", "\n*Withdrawn in 9.9.1.*\n\n**Scope:**"), "G-1.1",
             "STANDARD.md:9: G-1.1 is withdrawn but still has a Scope line"),
            ("no condition table", HEAD[:HEAD.index("| Condition")] + FIRST, "G-1.1",
             "STANDARD.md: no condition table (a line starting '| Condition (*skip unless*)')"),
            ("id not released", HEAD + FIRST + "\n" + SECOND, "G-1.1",
             "STANDARD.md:16: G-1.2 is not in tools/released-ids.txt; add it in the same change"),
        ]
        for name, standard, released, failure in cases:
            with self.subTest(name):
                root = self.root(standard, released)
                code, out, err = self.run_main("--root", str(root))
                self.assertEqual(code, 1)
                self.assertIn(failure + "\n", err)
                self.assertRegex(out, r"^\d+ rules, [1-9]\d* failure\(s\)\n$")
                self.assertFalse((root / "RULES.md").exists())


if __name__ == "__main__":
    unittest.main()
