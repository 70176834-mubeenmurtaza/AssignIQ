"""Score the example as text. Run from the repository root with python docs/verify.py."""
from pathlib import Path
import sys
import joblib
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.ml_engine import FEATURES, evaluate_files, parse_requirements
from src.overall_marks import overall_marks


def example():
    folder = ROOT / "docs" / "example"
    tasks = parse_requirements((folder / "brief.txt").read_text(encoding="utf-8"))
    submission = folder / "A1_A2_A3.py"
    files = [(submission.name, submission.read_bytes())]
    bundle = joblib.load(ROOT / "data" / "model.joblib")
    rows, evidence = [], []
    for task, features, matches in evaluate_files(files, tasks):
        score = bundle["model"].predict(pd.DataFrame([features])[FEATURES])[0]
        base = dict(student_id="S001", student_name="Demo Student", task=task)
        rows.append({**base, "predicted_marks": round(float(score), 2),
                     "status": "Teacher review required", **features})
        evidence.extend({**base, **match} for match in matches)
    return pd.DataFrame(rows), pd.DataFrame(evidence)


if __name__ == "__main__":
    results, evidence = example()
    summary = overall_marks(results)
    assert list(results.task) == ["A1", "A2", "A3"]
    assert results.predicted_marks.between(0, 10).all()
    assert set(evidence.task) == set(results.task)
    assert summary.tasks_scored.iloc[0] == 3
    assert summary.overall_marks.iloc[0] == summary.base_marks.iloc[0] + summary.bonus_marks.iloc[0]
    print("PASS | 3 scored tasks | evidence for each task | 1 overall result")
    print(results[["task", "predicted_marks"]].to_string(index=False))
    print("Overall", summary.overall_marks.iloc[0])
    if "--export" in sys.argv:
        with pd.ExcelWriter(ROOT / "docs/example/report.xlsx", engine="openpyxl") as writer:
            for name, frame in [("Overall Marks", summary), ("Results", results), ("Evidence", evidence)]:
                frame.to_excel(writer, sheet_name=name, index=False)
                sheet = writer.sheets[name]
                sheet.freeze_panes = "B2"
                sheet.auto_filter.ref = sheet.dimensions
                from openpyxl.styles import Font, PatternFill, Alignment
                for column in sheet.columns:
                    header = column[0]
                    header.fill = PatternFill("solid", fgColor="10294C")
                    header.font = Font(bold=True, color="8FF5F4")
                    sheet.column_dimensions[header.column_letter].width = min(60, max(len(str(c.value)) for c in column) + 5)
                    for cell in column[1:]:
                        cell.alignment = Alignment(vertical="center", wrap_text=True)
                sheet.row_dimensions[1].height = 26
                for row in range(2, sheet.max_row + 1):
                    sheet.row_dimensions[row].height = 160 if name == "Evidence" else 28
