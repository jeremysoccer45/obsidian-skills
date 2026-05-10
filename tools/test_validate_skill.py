"""Tests for tools/validate_skill.py.

Run from repo root:
    python -m unittest discover -s tools -p "test_*.py"
"""

from __future__ import annotations

import glob
import os
import subprocess
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(HERE)
VALIDATOR = os.path.join(HERE, "validate_skill.py")
FIXTURES = os.path.join(HERE, "test_fixtures")
VALID_FIXTURE = os.path.join(FIXTURES, "valid.md")
MISSING_NAME_FIXTURE = os.path.join(FIXTURES, "missing_name.md")


def run_validator(*paths: str) -> subprocess.CompletedProcess:
    """Invoke validate_skill.py with the given paths and capture output."""
    return subprocess.run(
        [sys.executable, VALIDATOR, *paths],
        capture_output=True,
        text=True,
    )


class ValidateSkillTests(unittest.TestCase):
    def test_valid_fixture_passes(self) -> None:
        result = run_validator(VALID_FIXTURE)
        self.assertEqual(
            result.returncode,
            0,
            f"valid fixture should pass.\nstdout={result.stdout}\nstderr={result.stderr}",
        )

    def test_missing_name_fails(self) -> None:
        result = run_validator(MISSING_NAME_FIXTURE)
        self.assertNotEqual(result.returncode, 0, "missing-name fixture must fail")
        # stderr must mention the offending key and a line number reference
        self.assertIn("name", result.stderr.lower())
        # filename:lineno format — look for the colon-number pattern
        self.assertRegex(result.stderr, r":\d+")

    def test_all_real_skills_pass(self) -> None:
        skills = sorted(glob.glob(os.path.join(REPO_ROOT, "skills", "*", "SKILL.md")))
        self.assertGreater(len(skills), 0, "expected to find real SKILL.md files")
        for skill_path in skills:
            with self.subTest(skill=skill_path):
                result = run_validator(skill_path)
                self.assertEqual(
                    result.returncode,
                    0,
                    f"real skill {skill_path} failed validation:\n{result.stderr}",
                )

    def test_nonexistent_path_fails(self) -> None:
        bogus = os.path.join(FIXTURES, "definitely_not_a_real_file_xyz.md")
        result = run_validator(bogus)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(bogus, result.stderr)
        # message should make the not-found nature obvious
        self.assertRegex(result.stderr.lower(), r"not found|no such")

    def test_multiple_paths(self) -> None:
        skills = sorted(glob.glob(os.path.join(REPO_ROOT, "skills", "*", "SKILL.md")))
        self.assertGreaterEqual(len(skills), 3, "need at least 3 real skills for this test")
        # Three valid → exit 0
        result_all_valid = run_validator(*skills[:3])
        self.assertEqual(
            result_all_valid.returncode,
            0,
            f"three valid skills should exit 0:\n{result_all_valid.stderr}",
        )
        # One valid + one invalid → exit non-zero
        result_mixed = run_validator(skills[0], MISSING_NAME_FIXTURE)
        self.assertNotEqual(result_mixed.returncode, 0)


if __name__ == "__main__":
    unittest.main()
