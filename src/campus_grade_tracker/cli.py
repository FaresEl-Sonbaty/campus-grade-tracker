from __future__ import annotations

import argparse
from pathlib import Path

from .grades import load_grades, write_report, write_svg_trend


def main() -> None:
    parser = argparse.ArgumentParser(description="Analyze German-scale course grades.")
    parser.add_argument("csv_path", help="CSV file with semester, course, credits, german_grade.")
    parser.add_argument("--out", default="reports/grade_report.md", help="Markdown report path.")
    parser.add_argument("--chart", default="reports/gpa_trend.svg", help="SVG trend path.")
    args = parser.parse_args()

    frame = load_grades(args.csv_path)
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.chart).parent.mkdir(parents=True, exist_ok=True)
    write_report(frame, args.out)
    write_svg_trend(frame, args.chart)
    print(f"Wrote {args.out} and {args.chart}")


if __name__ == "__main__":
    main()

