
import json
import re


# Common rubric: 10 marks per task
RUBRIC = {
    "introduction": 1.0,
    "dataset": 1.5,
    "methodology": 2.0,
    "implementation_reproducibility": 2.0,
    "results": 1.5,
    "analysis": 1.5,
    "report_format_ai_disclosure": 0.5
}


# Requirement categories and their detection keywords
CRITERIA_KEYWORDS = {
    "dataset": [
        "dataset",
        "samples",
        "features",
        "target",
        "uci",
        "kaggle"
    ],
    "eda": [
        "eda",
        "exploratory data analysis",
        "class distribution",
        "summary statistics",
        "correlation",
        "heat-map",
        "visualization"
    ],
    "preprocessing": [
        "preprocessing",
        "missing values",
        "duplicate",
        "scaling",
        "normalization",
        "tokenization",
        "cleaning"
    ],
    "data_splitting": [
        "train/test split",
        "train/test",
        "training set",
        "test set",
        "stratified",
        "70/15/15",
        "80/20"
    ],
    "models": [
        "models",
        "logistic regression",
        "random forest",
        "svm",
        "knn",
        "lstm",
        "gru",
        "cnn",
        "baseline"
    ],
    "hyperparameter_tuning": [
        "tuning",
        "gridsearchcv",
        "randomizedsearchcv",
        "cross-validation",
        "cross validation",
        "5-fold"
    ],
    "evaluation_metrics": [
        "accuracy",
        "precision",
        "recall",
        "f1",
        "roc-auc",
        "mae",
        "rmse",
        "r2",
        "bleu",
        "rouge"
    ],
    "results": [
        "results",
        "confusion matrix",
        "roc curve",
        "residual",
        "predicted versus actual",
        "performance"
    ],
    "analysis": [
        "analysis",
        "false positives",
        "false negatives",
        "feature importance",
        "limitations",
        "errors",
        "hallucination"
    ],
    "reproducibility": [
        "random seed",
        "random_state",
        "pipeline",
        "requirements.txt",
        "notebook",
        "reproducibility"
    ]
}


def extract_criteria(requirements_text):

    text = requirements_text.lower()

    extracted = {}

    for category, keywords in CRITERIA_KEYWORDS.items():

        matched_keywords = []

        for keyword in keywords:

            if keyword in text:
                matched_keywords.append(keyword)

        extracted[category] = {
            "detected": len(matched_keywords) > 0,
            "matched_keywords": matched_keywords
        }

    return extracted


def load_assignment_tasks(path="data/assignment_tasks.json"):

    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


def generate_criteria():

    tasks = load_assignment_tasks()

    output = {}

    for task in tasks:

        task_id = task["task_id"]

        output[task_id] = {
            "title": task["title"],
            "rubric": RUBRIC,
            "criteria": extract_criteria(
                task["requirements_text"]
            )
        }

    return output


def save_criteria():

    criteria = generate_criteria()

    output_path = "data/evaluation_criteria.json"

    with open(output_path, "w", encoding="utf-8") as file:

        json.dump(
            criteria,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\nEVALUATION CRITERIA GENERATED")
    print("=" * 50)

    print("Total tasks:", len(criteria))
    print("Output file:", output_path)

    for task_id, task_data in criteria.items():

        detected = sum(
            1 for item in task_data["criteria"].values()
            if item["detected"]
        )

        print(
            task_id,
            "-",
            task_data["title"],
            "| Detected categories:",
            detected
        )


if __name__ == "__main__":
    save_criteria()
