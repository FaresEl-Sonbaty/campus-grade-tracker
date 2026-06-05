# Campus Grade Tracker

A small Python project for tracking university grades on the German 1.0-5.0 scale. I made it because my GPA is reported differently from the 4.0 scale used in many internship applications, and I wanted a clearer way to monitor progress course by course.

The sample data is synthetic except for the general idea of GIU-style coursework.

## Features

- Reads course grades from CSV.
- Calculates weighted GPA on the German scale.
- Converts German grades to a rough 4.0 estimate for applications.
- Flags courses that have the largest effect on GPA.
- Writes a Markdown report and a simple SVG trend chart.

## Run it

```bash
python -m pip install -r requirements.txt
$env:PYTHONPATH="src"; python -m campus_grade_tracker.cli data/sample_grades.csv --out reports/grade_report.md --chart reports/gpa_trend.svg
```

Run tests:

```bash
python -m pip install -r requirements.txt
python tests/run_tests.py
```

## What I learned

This project helped me practice weighted averages, data validation, and writing analysis code that explains its assumptions instead of hiding them.
