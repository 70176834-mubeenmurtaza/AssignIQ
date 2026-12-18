<div align="center">
  <img src="assets/cap.svg" width="320" alt="Graduation cap above a glowing platform">
  <h1>AssignIQ</h1>
  <p><strong>AI-assisted grading. Teacher-led decisions.</strong></p>
  <p>Turn an assignment brief into a rubric, review submissions against it,<br>and export the evidence behind each suggested mark.</p>
  <p>
    <a href="#quick-start">Quick start</a> &nbsp; · &nbsp;
    <a href="#first-evaluation">First evaluation</a> &nbsp; · &nbsp;
    <a href="#scoring">Scoring</a> &nbsp; · &nbsp;
    <a href="#troubleshooting">Troubleshooting</a>
  </p>
</div>

---

## Choose your workflow

| | Universal assignments | Original A1–C3 |
|---|---|---|
| Best for | A new assignment with its own marking scheme | A course with tasks named A1 through C3 |
| Assignment brief | PDF, DOCX, TXT or Markdown | PDF or TXT |
| Submissions | Individual files or GitHub links in Excel | GitHub links in Excel |
| Scoring | Gemini applies a rubric you edit and approve | A Random Forest estimates marks from submission features |
| Gemini access | Required | Optional for written feedback |
| Review | Criterion scores and supporting evidence | Task scores, matching excerpts and overall marks |

> [!IMPORTANT]
> All marks are provisional. AssignIQ reads submission files without running student code. Check program behavior, results and missing evidence before releasing grades.

## Quick start

Use Python 3.12 and Git. Clone the repository and open the project folder.

```bash
git clone https://github.com/70176834-mubeenmurtaza/AssignIQ.git
cd AssignIQ
```

**Windows PowerShell**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

<details>
<summary><strong>macOS and Linux</strong></summary>

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

</details>

Open [localhost:8501](http://localhost:8501) or the local URL printed by Streamlit. Choose a mode in the sidebar and open **GitHub and Gemini settings**.

| Setting | When to use it |
|---|---|
| `GEMINI_API_KEY` | Generate a rubric, grade in Universal mode or request optional A1–C3 feedback |
| `GEMINI_MODEL` | Select a Gemini model available to your account |
| `GITHUB_TOKEN` | Read private repositories you have permission to access or use authenticated GitHub requests |

Enter credentials in the app or set these variables in a local `.env` file. Keep credentials, student spreadsheets, submissions and grade exports out of Git. Use only trusted model files when loading `.joblib` artifacts.

## First evaluation

### Try one submission

1. Select **Universal assignments**. Upload a brief and set the total marks.
2. Confirm you have permission to send assignment and submission excerpts to Google. Click **Generate rubric**.
3. Edit the criteria and weights. AssignIQ scales the weights to your chosen total.
4. Choose **Individual files**, enter the student details and attach the submission.
5. Approve the rubric, then click **Evaluate with universal rubric**. Review the evidence before exporting the Excel report.

### Evaluate a class

Create an `.xlsx` workbook with one row per student. The rows below are fictional. Replace the example links with accessible repositories.

| Student ID | Name | GitHub Repository Link |
|---|---|---|
| S001 | Alex Khan | https://github.com/example/submission-001 |
| S002 | Sam Noor | https://github.com/example/submission-002 |

In Universal mode, select **Bulk GitHub Excel** after generating the rubric. In Original mode, upload the workbook and assignment requirements, then select **Evaluate submissions**.

For Original mode, use matching task IDs in the brief and the submission paths. For example, a heading such as `Task A1 - Clean the dataset` matches both `A1/analysis.ipynb` and `reports/A1_report.pdf`.

## Scoring

**Universal assignments** use the approved rubric and the total marks selected by the teacher. Check any incomplete evidence before assigning a final score.

**Original A1–C3** uses TF-IDF similarity, code length, notebook output and report features to estimate each task score out of 10. The bundled model was trained on provisional heuristic labels. Its holdout error measures agreement with those labels. Accuracy against teacher grades remains unverified.

The [overall marks calculation](src/overall_marks.py) averages distinct scored tasks and rounds to two decimal places. At least three tasks are required. A student earns **one 5-mark bonus** for an average of 8.00 or higher or for scoring all nine tasks.

| Tasks scored | Average | Bonus | Overall |
|---:|---:|---:|---:|
| 2 | — | 0 | Pending review |
| 3 | 7.50 | 0 | 7.50 |
| 5 | 8.00 | 5 | 13.00 |
| 9 | 7.50 | 5 | 12.50 |
| 9 | 9.00 | 5 | 14.00 |

<details>
<summary><strong>Train the model with teacher-verified marks</strong></summary>

Export the task results for teacher labelling. Fill in `actual_marks` with verified scores from 0 to 10, keeping the feature columns intact. Open **Teacher review &amp; training**, upload the CSV and review the rows before training.

Training requires at least eight labelled tasks across four students. Back up the current model first. Keep the verified labels and replacement model in authorized storage.

</details>

## Troubleshooting

| Symptom | What to check |
|---|---|
| Overall marks show `None` | Fewer than three distinct A1–C3 tasks scored. Check the task-wise status and repository access. |
| GitHub download timed out | Check the connection and repository size. Verify that the repository opens with the account used for evaluation. |
| No matching tasks | Check task headings and filenames. For a different naming scheme, use Universal mode. |
| A PDF has no readable text | Apply OCR to scanned pages or upload a text version. |
| Rubric generation fails | Verify the Gemini key, model availability, readable brief and sharing permission. |

## Inside the project

| File | Responsibility |
|---|---|
| [app.py](app.py) | Streamlit workspace, evaluation and teacher review |
| [src/universal.py](src/universal.py) | Rubric generation, validation and grading |
| [src/excel_reader.py](src/excel_reader.py) | Spreadsheet headers and student records |
| [src/ml_engine.py](src/ml_engine.py) | Document extraction, feature calculation and model training |
| [src/overall_marks.py](src/overall_marks.py) | Task aggregation and bonus rules |

<div align="center"><a href="#assigniq">Back to top ↑</a></div>
