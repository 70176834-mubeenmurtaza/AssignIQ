
import re
import os


KEYWORDS = {
    "dataset": [
        "dataset", "data source", "records",
        "observations", "samples"
    ],
    "methodology": [
        "methodology", "proposed method",
        "approach", "workflow", "pipeline"
    ],
    "preprocessing": [
        "preprocessing", "missing values",
        "outliers", "normalization",
        "standardization", "encoding"
    ],
    "models": [
        "linear regression", "logistic regression",
        "random forest", "decision tree",
        "support vector machine", "svm",
        "gradient boosting", "k-means",
        "neural network", "xgboost"
    ],
    "metrics": [
        "accuracy", "precision", "recall",
        "f1-score", "rmse", "mae",
        "r2 score", "confusion matrix"
    ],
    "results": [
        "results", "findings", "performance",
        "evaluation", "experiment"
    ],
    "analysis": [
        "discussion", "analysis",
        "limitations", "conclusion",
        "future work"
    ],
    "ai_disclosure": [
        "ai disclosure", "artificial intelligence disclosure",
        "chatgpt", "generative ai"
    ]
}


def count_keywords(text, keywords):
    text = text.lower()

    return sum(
        len(re.findall(
            r"(?<!\w)" + re.escape(keyword.lower()) + r"(?!\w)",
            text
        ))
        for keyword in keywords
    )


def extract_task_features(extracted_data):

    valid_task_codes = [
        "A1", "A2", "A3",
        "B1", "B2", "B3",
        "C1", "C2", "C3"
    ]

    tasks = {}

    for item in extracted_data:

        normalized_path = item["file"].replace("\\", "/")
        parts = normalized_path.split("/")

        if "submissions" not in parts:
            continue

        submissions_index = parts.index("submissions")

        if len(parts) <= submissions_index + 2:
            continue

        student_folder = parts[submissions_index + 1]

        # Find actual task folder using task code
        task_name = None

        for part in parts[submissions_index + 2:]:

            normalized_part = part.upper()

            for code in valid_task_codes:

                if normalized_part.startswith(code + "_") or normalized_part.startswith("TASK_" + code):
                    task_name = part
                    break

            if task_name:
                break

        # Ignore files without a recognizable task folder
        if not task_name:
            continue

        if task_name not in tasks:
            tasks[task_name] = {
                "report_text": "",
                "code": "",
                "notebook_outputs": ""
            }

        if item["type"] == "PDF":

            tasks[task_name]["report_text"] += "\n" + item["content"]

        elif item["type"] == "Notebook":

            content = item["content"]

            if "error" not in content:
                tasks[task_name]["code"] += "\n" + content.get("code", "")
                tasks[task_name]["notebook_outputs"] += (
                    "\n" + content.get("outputs", "")
                )

    feature_records = []

    for task_name, content in tasks.items():

        report = content["report_text"]
        code = content["code"]
        outputs = content["notebook_outputs"]

        combined_text = report + "\n" + code + "\n" + outputs

        features = {
            "task": task_name,
            "report_word_count": len(report.split()),
            "report_heading_count": len(
                re.findall(
                    r"(?m)^\s*(?:[IVX]+\.|\d+(?:\.\d+)*\.?)\s+\S+",
                    report
                )
            ),
            "code_lines": len(code.splitlines()),
            "code_comment_lines": sum(
                1 for line in code.splitlines()
                if line.strip().startswith("#")
            ),
            "function_count": len(
                re.findall(r"(?m)^\s*def\s+\w+", code)
            ),
            "class_count": len(
                re.findall(r"(?m)^\s*class\s+\w+", code)
            ),
            "import_count": len(
                re.findall(r"(?m)^\s*(?:import|from)\s+", code)
            ),
            "output_characters": len(outputs),
        }

        for category, keywords in KEYWORDS.items():
            features[category + "_mentions"] = count_keywords(
                combined_text,
                keywords
            )

        feature_records.append(features)

    return feature_records

    tasks = {}

    for item in extracted_data:

        normalized_path = item["file"].replace("\\", "/")
        parts = normalized_path.split("/")

        if item["type"] == "PDF":
            task_name = parts[-3]

        elif item["type"] == "Notebook":
            task_name = parts[-2]

        else:
            continue

        if task_name not in tasks:
            tasks[task_name] = {
                "report_text": "",
                "code": "",
                "notebook_outputs": ""
            }

        if item["type"] == "PDF":
            tasks[task_name]["report_text"] = item["content"]

        elif item["type"] == "Notebook":

            content = item["content"]

            if "error" not in content:
                tasks[task_name]["code"] = content.get("code", "")
                tasks[task_name]["notebook_outputs"] = (
                    content.get("outputs", "")
                )

    feature_records = []

    for task_name, content in tasks.items():

        report = content["report_text"]
        code = content["code"]
        outputs = content["notebook_outputs"]

        combined_text = report + "\n" + code + "\n" + outputs

        features = {
            "task": task_name,

            "report_word_count": len(report.split()),

            "report_heading_count": len(
                re.findall(
                    r"(?m)^\s*(?:[IVX]+\.|\d+(?:\.\d+)*\.?)\s+\S+",
                    report
                )
            ),

            "code_lines": len(code.splitlines()),

            "code_comment_lines": sum(
                1 for line in code.splitlines()
                if line.strip().startswith("#")
            ),

            "function_count": len(
                re.findall(r"(?m)^\s*def\s+\w+", code)
            ),

            "class_count": len(
                re.findall(r"(?m)^\s*class\s+\w+", code)
            ),

            "import_count": len(
                re.findall(r"(?m)^\s*(?:import|from)\s+", code)
            ),

            "output_characters": len(outputs),
        }

        for category, keywords in KEYWORDS.items():

            features[category + "_mentions"] = count_keywords(
                combined_text,
                keywords
            )

        feature_records.append(features)

    return feature_records
