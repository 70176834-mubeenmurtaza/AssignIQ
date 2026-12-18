<a name="top"></a>
<div align="center">
  <a href="https://assigniq-phi.vercel.app/"><img src="docs/screenshots/intro.png" width="480" alt="AssignIQ — AI-powered assignment evaluation"></a>
  <h1>AssignIQ — AI Assignment Evaluator</h1>
  <p><strong>AI-assisted grading. Teacher-led decisions.</strong></p>
  <p>
    <a href="https://assigniq-phi.vercel.app/"><strong>Launch AssignIQ ↗</strong></a> &nbsp; · &nbsp;
    <a href="#visual-walkthrough">See the walkthrough</a> &nbsp; · &nbsp;
    <a href="docs/example/report.xlsx?raw=true">Download sample report</a> &nbsp; · &nbsp;
    <a href="#verify-the-example">Verify the example</a>
  </p>
</div>

Review one submission or a whole class. AssignIQ turns an assignment brief into an editable rubric, connects suggested marks to evidence in student files, and exports the results to Excel.

[![AssignIQ teacher workspace with the assignment brief uploader and total marks control](docs/screenshots/workspace.png)](https://assigniq-phi.vercel.app/)

## One assignment, three views

| 01 · Define the rubric | 02 · Load a class | 03 · Review marks |
|:---:|:---:|:---:|
| [![Rubric editor entry screen](docs/screenshots/workspace.png)](docs/screenshots/workspace.png) | [![Class spreadsheet and assignment upload controls](docs/screenshots/classroom.png)](docs/screenshots/classroom.png) | [![Three scored tasks in the evaluation overview](docs/screenshots/results.png)](docs/screenshots/results.png) |
| Set the total and edit criteria | Match GitHub work to tasks | Check the evidence and export |

## Project at a glance

| | |
|---|---|
| **Live website** | [Open AssignIQ on Vercel](https://assigniq-phi.vercel.app/) · [Mobile preview](docs/screenshots/mobile.png) |
| **Example files** | [Assignment brief](docs/example/brief.txt) · [Python submission](docs/example/A1_A2_A3.py) · [Excel report](docs/example/report.xlsx?raw=true) |
| **Run locally** | [Windows, macOS and Linux](#quick-start) · [Dependencies](requirements.txt) |
| **Built with** | Python · Streamlit · Gemini · scikit-learn · pandas · PyMuPDF |
| **Reports** | Excel results and evidence · CSV for teacher labelling in Original mode |
| **Verification** | [Offline check](#verify-the-example) · [Scoring rules](#scoring) · [Source code](#follow-the-code) |

## Visual walkthrough

### 1. Try a single submission in your browser

<img align="right" src="docs/screenshots/mobile.png" width="195" alt="AssignIQ on a narrow mobile screen">

1. Save the [brief](docs/example/brief.txt?raw=true) and [sample submission](docs/example/A1_A2_A3.py?raw=true). On GitHub, use **Download raw file** if the file opens as text.
2. [Launch AssignIQ](https://assigniq-phi.vercel.app/) and select **Universal assignments**. Upload the brief and set the total to **10**.
3. Enter your Gemini API key in **GitHub and Gemini settings**. Confirm permission to share the material with Google, then select **Generate rubric**.
4. Review the weights. Make sure the rubric asks for a test with an empty list.
5. Choose **Individual files**, enter a fictional name and ID, and upload the Python file. Approve the rubric and select **Evaluate with universal rubric**.

**What should you look for?** The sample calculates the mean correctly for the supplied readings. It handles an empty list, but the student omitted the requested test for that case. Look for this distinction in the feedback.

<br clear="right">

> [!TIP]
> No Gemini key? [Open the sample report](docs/example/report.xlsx?raw=true) or [run the local example](#verify-the-example). Both use Original mode. Gemini scores can differ.

### 2. Evaluate a class from Excel

Prepare an `.xlsx` workbook with one row per student. Replace the placeholder below with an accessible repository URL.

| Student ID | Name | GitHub Repository Link |
|---|---|---|
| S001 | Demo Student | `https://github.com/OWNER/REPOSITORY` |

In **Universal assignments**, choose **Bulk GitHub Excel** after reviewing your rubric. For assignments organized by task ID, choose **Original A1–C3**, upload the workbook and brief, then click **Evaluate submissions**.

[![Original mode showing the two upload areas and optional Gemini feedback](docs/screenshots/classroom.png)](docs/screenshots/classroom.png)

Use identifiers such as `A1` in filenames or folders. The heading `Task A1 - Clean the daily readings` matches `A1/analysis.ipynb`. Our example uses `A1_A2_A3.py` because all three tasks share one file.

### 3. Review the evidence

The local example scores a fictional submission with the bundled Random Forest. Its three suggested marks are **6.13**, **6.49** and **6.13**, giving an average of **6.25 / 10**.

[![Evaluation overview for Demo Student showing three tasks, an average of 6.25 and zero unscored rows](docs/screenshots/results.png)](docs/screenshots/results.png)

Open the [sample workbook](docs/example/report.xlsx?raw=true) and follow one score through the three sheets.

| Sheet | Review question |
|---|---|
| **Overall Marks** | How many distinct tasks contributed to the grade? |
| **Results** | Which features and predicted marks belong to A3? |
| **Evidence** | Does the excerpt actually demonstrate the requested empty-list test? |

> [!IMPORTANT]
> AssignIQ analyzes files without executing student code. Comments can resemble requirements even when implementation or tests are missing. Verify the evidence before awarding marks.

## How the two modes work

| Stage | Universal assignments | Original A1–C3 |
|---|---|---|
| Read the brief | PDF, DOCX, TXT or Markdown | PDF or TXT with task headings |
| Collect submissions | Individual files or GitHub links in Excel | GitHub links in Excel |
| Assess work | Gemini applies the rubric you approve | TF-IDF compares text with requirements, then a Random Forest estimates marks |
| Review | Inspect criterion scores and missing evidence | Inspect task scores and matching excerpts |
| Gemini access | Required | Optional for written feedback |

The [hosted app](https://assigniq-phi.vercel.app/) accepts files up to **4 MB each**. Use the local version for model training. Keep student data out of public repositories and only share excerpts with external services when authorized.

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

## Verify the example

After installing the dependencies, run this command from the repository root with the project environment active. On Windows, use `.\.venv\Scripts\python.exe` in place of `python` if needed.

```bash
python docs/verify.py
```

```text
PASS | 3 scored tasks | evidence for each task | 1 overall result
```

The [check](docs/verify.py) reads the sample as text, computes features, predicts marks and verifies the overall calculation. It runs without GitHub or Gemini requests. Add `--export` to regenerate the sample workbook. Retraining the model can change the individual predictions.

## Follow the code

| Stage | Implementation |
|---|---|
| Teacher workspace | [app.py](app.py) · [Universal workflow](src/universal_ui.py) |
| Student roster and repositories | [Excel reader](src/excel_reader.py) · [Repository downloads](src/ml_engine.py) |
| Assessment | [Rubric and criteria](src/universal.py) · [Feature extraction and model](src/ml_engine.py) |
| Review | [Optional feedback](src/ai_review.py) · [Overall marks](src/overall_marks.py) |

## Troubleshooting

| Symptom | What to check |
|---|---|
| Overall marks show `None` | Fewer than three distinct A1–C3 tasks scored. Check the task-wise status and repository access. |
| GitHub download timed out | Check the connection and repository size. Verify that the repository opens with the account used for evaluation. |
| No matching tasks | Check task headings and filenames. For a different naming scheme, use Universal mode. |
| A PDF has no readable text | Apply OCR to scanned pages or upload a text version. |
| Rubric generation fails | Verify the Gemini key, model availability, readable brief and sharing permission. |

---

<div align="center">
  <a href="https://assigniq-phi.vercel.app/"><strong>Launch AssignIQ ↗</strong></a> &nbsp; · &nbsp;
  <a href="https://github.com/70176834-mubeenmurtaza/AssignIQ/issues">Report an issue</a> &nbsp; · &nbsp;
  <a href="#top">Back to top ↑</a>
</div>
