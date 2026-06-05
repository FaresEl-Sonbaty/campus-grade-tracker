from __future__ import annotations

from pathlib import Path

import pandas as pd


REQUIRED_COLUMNS = {"semester", "course", "credits", "german_grade"}


def load_grades(path: str | Path) -> pd.DataFrame:
    frame = pd.read_csv(path)
    missing = REQUIRED_COLUMNS.difference(frame.columns)
    if missing:
        raise ValueError(f"missing required columns: {', '.join(sorted(missing))}")
    frame["credits"] = pd.to_numeric(frame["credits"])
    frame["german_grade"] = pd.to_numeric(frame["german_grade"])
    if (frame["german_grade"] < 1.0).any() or (frame["german_grade"] > 5.0).any():
        raise ValueError("German grades must be between 1.0 and 5.0")
    return frame


def weighted_gpa(frame: pd.DataFrame) -> float:
    weighted_sum = (frame["credits"] * frame["german_grade"]).sum()
    credits = frame["credits"].sum()
    return round(float(weighted_sum / credits), 2)


def german_to_us_estimate(german_grade: float) -> float:
    if german_grade <= 1.0:
        return 4.0
    if german_grade >= 4.0:
        return 0.0
    return round(max(0.0, 4.0 - ((german_grade - 1.0) / 3.0) * 4.0), 2)


def semester_summary(frame: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for semester, group in frame.groupby("semester"):
        rows.append(
            {
                "semester": int(semester),
                "credits": int(group["credits"].sum()),
                "german_gpa": weighted_gpa(group),
            }
        )
    return pd.DataFrame(rows).sort_values("semester")


def improvement_targets(frame: pd.DataFrame, limit: int = 3) -> pd.DataFrame:
    result = frame.copy()
    result["impact_score"] = result["credits"] * result["german_grade"]
    return result.sort_values(["impact_score", "credits"], ascending=False).head(limit)


def write_report(frame: pd.DataFrame, path: str | Path) -> None:
    overall = weighted_gpa(frame)
    us_estimate = german_to_us_estimate(overall)
    terms = semester_summary(frame)
    targets = improvement_targets(frame)
    lines = [
        "# Grade Report",
        "",
        f"- Weighted German GPA: {overall:.2f}",
        f"- Rough 4.0-scale estimate: {us_estimate:.2f}",
        "",
        "## Semester Trend",
        "",
        "| Semester | Credits | German GPA |",
        "| ---: | ---: | ---: |",
    ]
    for row in terms.to_dict("records"):
        lines.append(f"| {row['semester']} | {row['credits']} | {row['german_gpa']:.2f} |")
    lines.extend(["", "## Highest-Impact Courses To Watch", ""])
    lines.extend(f"- {row['course']} ({row['credits']} credits, grade {row['german_grade']})" for row in targets.to_dict("records"))
    Path(path).write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_svg_trend(frame: pd.DataFrame, path: str | Path) -> None:
    terms = semester_summary(frame).to_dict("records")
    width, height = 620, 260
    left, top, chart_w, chart_h = 70, 40, 500, 160
    points = []
    max_semester = max(row["semester"] for row in terms) or 1
    for row in terms:
        x = left + ((row["semester"] - 1) / max(1, max_semester - 1)) * chart_w
        y = top + ((row["german_gpa"] - 1.0) / 4.0) * chart_h
        points.append((x, y, row))
    polyline = " ".join(f"{x:.1f},{y:.1f}" for x, y, _ in points)
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        '<text x="20" y="25" font-family="Arial" font-size="18" font-weight="700">German GPA Trend</text>',
        f'<line x1="{left}" y1="{top}" x2="{left}" y2="{top + chart_h}" stroke="#333"/>',
        f'<line x1="{left}" y1="{top + chart_h}" x2="{left + chart_w}" y2="{top + chart_h}" stroke="#333"/>',
        f'<polyline points="{polyline}" fill="none" stroke="#3366aa" stroke-width="3"/>',
    ]
    for x, y, row in points:
        parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="#3366aa"/>')
        parts.append(f'<text x="{x - 10:.1f}" y="{top + chart_h + 24}" font-family="Arial" font-size="12">S{row["semester"]}</text>')
        parts.append(f'<text x="{x - 14:.1f}" y="{y - 10:.1f}" font-family="Arial" font-size="12">{row["german_gpa"]:.2f}</text>')
    parts.append('<text x="20" y="235" font-family="Arial" font-size="12">Lower is better on the German scale.</text>')
    parts.append("</svg>")
    Path(path).write_text("\n".join(parts), encoding="utf-8")

