from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from campus_grade_tracker.grades import german_to_us_estimate, load_grades, semester_summary, weighted_gpa


def test_weighted_gpa_uses_credits() -> None:
    frame = load_grades(ROOT / "data" / "sample_grades.csv")
    assert weighted_gpa(frame) == 1.78


def test_german_to_us_estimate_bounds() -> None:
    assert german_to_us_estimate(1.0) == 4.0
    assert german_to_us_estimate(4.0) == 0.0


def test_semester_summary_has_three_terms() -> None:
    frame = load_grades(ROOT / "data" / "sample_grades.csv")
    summary = semester_summary(frame)
    assert list(summary["semester"]) == [1, 2, 3]


if __name__ == "__main__":
    test_weighted_gpa_uses_credits()
    test_german_to_us_estimate_bounds()
    test_semester_summary_has_three_terms()
    print("3 tests passed")
