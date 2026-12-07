"""Score a graded response against the rubric.

Fill in a copy of rubric/grading_sheet_template.csv with "yes" or "no" in the
`met` column for each criterion, then run:

    python scripts/score_response.py path/to/grading_sheet.csv
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def score(sheet_path: Path) -> dict:
    rubric = pd.read_csv(ROOT / "rubric" / "rubric.csv")
    sheet = pd.read_csv(sheet_path, dtype=str).fillna("")
    merged = rubric.merge(sheet, on="id", how="left")
    answers = merged["met"].str.strip().str.lower()
    if not answers.isin(["yes", "no"]).all():
        missing = merged.loc[~answers.isin(["yes", "no"]), "id"].tolist()
        raise ValueError(f"Mark every criterion yes or no; missing or invalid: {missing}")
    met = answers == "yes"
    earned = int(merged.loc[met, "points"].sum())
    failed = merged.loc[~met, ["id", "points", "failure_tag", "criterion"]]
    return {
        "score": earned,
        "max": int(merged["points"].sum()),
        "fraction": earned / merged["points"].sum(),
        "failed": failed,
        "failures_by_tag": failed.groupby("failure_tag")["points"].sum().sort_values(ascending=False),
    }


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    result = score(Path(sys.argv[1]))
    print(f"Score: {result['score']}/{result['max']} ({result['fraction']:.0%})")
    if not result["failed"].empty:
        print("\nCriteria not met:")
        for _, r in result["failed"].iterrows():
            print(f"  {r.id} ({r.points} pts, {r.failure_tag}): {r.criterion}")
        print("\nPoints lost by failure type:")
        for tag, pts in result["failures_by_tag"].items():
            print(f"  {tag}: {pts}")


if __name__ == "__main__":
    main()
