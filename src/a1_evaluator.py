
import json
import re
from pathlib import Path


RULES_PATH = Path("data/task_requirement_rules.json")
CORPUS_PATH = Path("data/a1_evidence_corpus.json")
OUTPUT_PATH = Path("data/a1_evaluation_results.json")


RULE_PATTERNS = {

       "A1-01": [
        r"load_breast_cancer|breast\s+cancer\s+wisconsin",
        r"\b569\b",
        r"\b30\b|30\s+(?:features|predictors|columns)"
    ],

    "A1-02": [
        r"\b212\b",
        r"\b357\b",
        r"malignant|benign"
    ],

    "A1-03": [
        r"\.describe\s*\(|summary\s+statistics|describe\s*\(\s*\)"
    ],

    "A1-04": [
        r"heatmap|sns\.heatmap"
    ],

    "A1-05": [
        r"correlation|corr\s*\(",
        r"radius.{0,150}perimeter|perimeter.{0,150}area|"
        r"radius.{0,150}area|highly correlated|strong correlation|"
        r"multicollinear|collinearity"
    ],

    "A1-06": [
        r"train_test_split",
        r"stratify\s*=\s*(?:y|target|labels)"
    ],

    "A1-07": [
        r"random_state\s*=|np\.random\.seed|random\.seed|SEED\s*="
    ],

    "A1-08": [
        r"Pipeline|make_pipeline",
        r"StandardScaler|MinMaxScaler|RobustScaler"
    ],

    "A1-09": [
        r"LogisticRegression",
        r"SVC|KNeighborsClassifier",
        r"RandomForestClassifier|GradientBoostingClassifier"
    ],

    "A1-10": [
        r"GridSearchCV|RandomizedSearchCV",
        r"param_grid|param_distributions|ParameterGrid"
    ],

    "A1-11": [
        r"StratifiedKFold\s*\(\s*(?:n_splits\s*=\s*)?5(?:\s*[,)]|\s*$)|"
        r"\bcv\s*=\s*5\b"
    ],

    
"A1-12": [
    r"\bX_test\b|\bx_test\b|\bXte\b|\bXs\b|"
    r"\bXt\b|\bX_te\b|\bXtest\b|"
    r"X_test_scaled|X_test_transformed|X_test_final",
    r"\.(?:predict|predict_proba|decision_function)\s*\(|"
    r"def\s+\w+\s*\([^)]*\bXt\b",
    r"accuracy_score|precision_score|recall_score|f1_score|"
    r"roc_auc_score|classification_report|confusion_matrix"
],


    "A1-13": [
        r"accuracy_score|accuracy",
        r"precision_score|precision",
        r"recall_score|recall|sensitivity",
        r"f1_score|f1",
        r"roc_auc_score|roc.?auc"
    ],

    "A1-14": [
        r"confusion_matrix|ConfusionMatrixDisplay",
        r"roc_curve\s*\(|"
        r"RocCurveDisplay\.from_predictions|"
        r"RocCurveDisplay\.from_estimator|"
        r"plot_roc_curve|plot\s*\(\s*fpr"
    ],

    "A1-15": [
        r"cross.?val|cross.?validation|StratifiedKFold|"
        r"GridSearchCV|cross_validate|cross_val_score"
    ],

    "A1-16": [
        r"threshold|decision threshold|classification threshold",
        r"recall|sensitivity",
        r"(?:0?\.95|95\s*%)"
    ],

    "A1-17": [
        r"precision",
        r"before|after|original|adjusted|threshold|default"
    ],

    "A1-18": [
        r"accuracy",
        r"misleading|false negative|class imbalance|"
        r"imbalanced|limitation|limitations|accuracy alone|"
        r"not sufficient|not reliable"
    ],

   "A1-19": [
    r"threshold|decision threshold|classification threshold",
    r"false negative|false negatives|\bFN\b|false positive|false positives|\bFP\b",
    r"precision|recall|trade.?off|missed malignant|missed cases"
],
    "A1-20": [
        r"feature_importances_|"
        r"permutation_importance\s*\(|"
        r"coef_|feature importance|feature importance scores",
        r"correlation|correlated|multicollinearity|"
        r"highly correlated|correlation impact|collinearity"
    ]
}


def extract_student_text(student):

    collected_text = []

    for file_data in student.get("files", []):

        if not isinstance(file_data, dict):
            continue

        if "error" in file_data:
            continue

        content = file_data.get("content", [])

        if isinstance(content, str):
            collected_text.append(content)

        elif isinstance(content, list):

            for section in content:

                if not isinstance(section, dict):
                    continue

                collected_text.append(
                    str(section.get("source", ""))
                )

                collected_text.append(
                    str(section.get("text", ""))
                )

                outputs = section.get("outputs", [])

                if isinstance(outputs, list):

                    for output in outputs:

                        if isinstance(output, dict):

                            collected_text.append(
                                str(output.get("text", ""))
                            )

                            collected_text.append(
                                str(output.get("data", ""))
                            )

                        else:
                            collected_text.append(str(output))

    return "\n".join(collected_text)


def find_evidence(text, pattern):

    try:

        matches = list(
            re.finditer(
                pattern,
                text,
                re.IGNORECASE
            )
        )

    except re.error:
        return []

    evidence = []

    for match in matches[:5]:

        start = max(0, match.start() - 120)
        end = min(len(text), match.end() + 180)

        evidence.append(
            text[start:end].replace("\n", " ")
        )

    return evidence



def check_cv_statistics(text):

    cv_pattern = (
        r"cross.?val|cross.?validation|StratifiedKFold|"
        r"GridSearchCV|cross_validate|cross_val_score"
    )

    has_cv = bool(
        re.search(cv_pattern, text, re.IGNORECASE)
    )

    mean_patterns = [
        r"mean_test_score",
        r"\bcv_\w*_mean\b",
        r"\bmean\s+(?:CV|cross.validation)",
        r"CV.{0,100}mean",
        r"mean.{0,100}CV",
        r"\bbest_score_\b",
        r"\b(?:cv|fold)_scores?\s*\.\s*mean\s*\(",
        r"np\.mean\s*\(\s*(?:cv|fold)_scores?\b"
    ]

   
    std_patterns = [
        r"std_test_score",
        r"\bcv_\w*_std\b",
        r"CV.{0,100}standard deviation",
        r"standard deviation.{0,100}CV",
        r"CV.{0,100}\bstd\b",
        r"\bstd\b.{0,100}CV",
        r"\b(?:cv|fold)_scores?\s*\.\s*std\s*\(",
        r"np\.std\s*\(\s*(?:cv|fold)_scores?\b",
        r"CV.{0,100}(?:\+/-|±)",
        r"\bscores\s*\[[^\]]+\]\s*=\s*[^;\n]*\.std\s*\(",
        r"CV\s+ROC[- ]?AUC.{0,100}\+/-",
        r"CV\s+F1.{0,100}\+/-",
        r"cross_val_score[\s\S]{0,1000}?\b\w+\s*\.\s*std\s*\(",
    ]


    mean_evidence = []
    std_evidence = []

    if has_cv:

        for pattern in mean_patterns:
            mean_evidence.extend(
                find_evidence(text, pattern)
            )

        for pattern in std_patterns:
            std_evidence.extend(
                find_evidence(text, pattern)
            )

    return {
        "has_cv": has_cv,
        "has_mean": bool(mean_evidence),
        "has_std": bool(std_evidence),
        "evidence": (
            mean_evidence[:3] +
            std_evidence[:3]
        )
    }



def check_model_tuning(text):
    """
    Detect hyperparameter tuning of at least two models.

    Recognizes:
    1. Separate GridSearchCV / RandomizedSearchCV objects.
    2. Model configuration loops.
    3. Pipeline and parameter-grid loops.
    4. Training-data fit evidence.

    Pattern-based screening only; manual verification is
    still required.
    """

    search_pattern = (
        r"\b(?:GridSearchCV|RandomizedSearchCV)\s*\("
    )

    search_count = len(
        re.findall(search_pattern, text, re.IGNORECASE)
    )

    has_grid = bool(
    re.search(
        r"param_grid|param_grids|param_distributions|"
        r"ParameterGrid|best_params_|\bgrids\s*=\s*\{|\bgrids\.items\s*\(",
        text,
        re.IGNORECASE
    )
)

    # Check whether search objects are fitted.
    train_fit_patterns = [
        r"\.fit\s*\(\s*X_train\s*,\s*y_train",
        r"\.fit\s*\(\s*Xtr\s*,\s*ytr",
        r"\.fit\s*\(\s*X_tr\s*,\s*y_tr",
        r"\.fit\s*\(\s*X_train_scaled\s*,\s*y_train",
        r"\.fit\s*\(\s*X_train_transformed\s*,\s*y_train"
    ]

    has_train_fit = any(
        re.search(pattern, text, re.IGNORECASE)
        for pattern in train_fit_patterns
    )

    has_any_fit = bool(
        re.search(r"\.fit\s*\(", text, re.IGNORECASE)
    )

    model_patterns = [
        r"LogisticRegression",
        r"\bSVC\b",
        r"RandomForestClassifier",
        r"GradientBoostingClassifier",
        r"KNeighborsClassifier"
    ]

    detected_models = [
        pattern for pattern in model_patterns
        if re.search(pattern, text, re.IGNORECASE)
    ]

    # Recognize loops over model configurations.
    loop_patterns = [
        r"for\s+\w+.*?\bin\s+"
        r"(?:models|model_specs|model_configs|models_config|"
        r"tuning_specs|grids|SPECS)\.items\s*\(",

        r"for\s+\w+\s+in\s+"
        r"(?:pipelines|models|model_names|model_configs)",

        r"for\s+\w+.*?\bin\s+"
        r"(?:zip\s*\(\s*)?(?:pipelines|models|"
        r"param_grids|grids)"
    ]

    has_model_loop = any(
        re.search(
            pattern,
            text,
            re.IGNORECASE | re.DOTALL
        )
        for pattern in loop_patterns
    )

    # Check for a loop that uses a model and its parameter grid.
    has_grid_mapping = bool(
        re.search(
            r"param_grids\s*\[|"
            r"param_grid\s*\[|"
            r"grids\s*\[|"
            r"grid\s*=\s*\w+",
            text,
            re.IGNORECASE
        )
    )

    # Two or more separately defined search calls.
    separate_searches = search_count >= 2

    # A single search call inside a loop can tune multiple models.
    loop_tuning = (
        search_count >= 1
        and has_model_loop
        and has_grid
        and (
            len(detected_models) >= 2
            or has_grid_mapping
        )
    )

    # Search must be accompanied by fitting evidence.
    has_fit = has_train_fit or (
        has_any_fit
        and (separate_searches or loop_tuning)
    )

    tuning_detected = (
        has_grid
        and has_fit
        and (separate_searches or loop_tuning)
    )

    return {
        "tuning_detected": tuning_detected,
        "search_count": search_count,
        "has_fit": has_fit,
        "has_grid": has_grid,
        "has_model_loop": has_model_loop,
        "detected_models": detected_models
    }



def evaluate_requirement(text, rule):

    rule_id = rule.get("id")

    patterns = RULE_PATTERNS.get(rule_id, [])

    if not patterns:

        return {
            "status": "REVIEW",
            "matched_patterns": [],
            "evidence": [],
            "reason": "No evaluation pattern configured."
        }

    matched_patterns = []
    all_evidence = []

    for pattern in patterns:

        evidence = find_evidence(text, pattern)

        if evidence:

            matched_patterns.append(pattern)
            all_evidence.extend(evidence)

    # A1-10: Hyperparameter tuning
    if rule_id == "A1-10":

        tuning = check_model_tuning(text)

        if tuning["tuning_detected"]:

            return {
                "status": "PASS",
                "matched_patterns": matched_patterns,
                "evidence": all_evidence[:10],
                "reason": (
                    "Multiple-model hyperparameter tuning "
                    "evidence detected. Actual execution and "
                    "correctness still require manual verification."
                )
            }

        return {
            "status": "REVIEW",
            "matched_patterns": matched_patterns,
            "evidence": all_evidence[:10],
            "reason": (
                "Evidence is insufficient to establish "
                "hyperparameter tuning of at least two models."
            )
        }

    # A1-15: CV mean and standard deviation
    if rule_id == "A1-15":

        cv_result = check_cv_statistics(text)

        matched_patterns = []

        if cv_result["has_cv"]:
            matched_patterns.append("Cross-validation method")

        if cv_result["has_mean"]:
            matched_patterns.append("CV mean evidence")

        if cv_result["has_std"]:
            matched_patterns.append("CV standard deviation evidence")

        all_evidence.extend(cv_result["evidence"])

        if (
            cv_result["has_cv"]
            and cv_result["has_mean"]
            and cv_result["has_std"]
        ):

            status = "PASS"

            reason = (
                "Cross-validation, mean and standard deviation "
                "evidence found. Numerical correctness requires "
                "manual verification."
            )

        else:

            status = "REVIEW"

            reason = (
                "Cross-validation, mean or standard deviation "
                "evidence is incomplete."
            )

    elif len(matched_patterns) == len(patterns):

        status = "PASS"

        reason = (
            "All configured evidence patterns were found. "
            "Implementation correctness is not yet verified."
        )

    else:

        status = "REVIEW"

        reason = "Some required evidence patterns were not found."

    return {
        "status": status,
        "matched_patterns": matched_patterns,
        "evidence": all_evidence[:10],
        "reason": reason
    }


def main():

    with open(
        RULES_PATH,
        "r",
        encoding="utf-8"
    ) as file:

        all_rules = json.load(file)

    with open(
        CORPUS_PATH,
        "r",
        encoding="utf-8"
    ) as file:

        students = json.load(file)

    a1_rules = all_rules.get("A1", [])

    results = []

    for student in students:

        student_text = extract_student_text(student)

        student_result = {
            "student_id": student.get("student_id"),
            "task": "A1",
            "requirements": []
        }

        for rule in a1_rules:

            evaluation = evaluate_requirement(
                student_text,
                rule
            )

            student_result["requirements"].append({

                "requirement_id": rule.get("id"),

                "requirement": rule.get("requirement"),

                "rubric_section": rule.get("rubric_section"),

                "status": evaluation["status"],

                "reason": evaluation["reason"],

                "matched_patterns": evaluation["matched_patterns"],

                "evidence": evaluation["evidence"]

            })

        results.append(student_result)

    OUTPUT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(
        OUTPUT_PATH,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            results,
            file,
            indent=4,
            ensure_ascii=False
        )

    total_pass = 0
    total_review = 0
    total_fail = 0

    for student in results:

        for requirement in student["requirements"]:

            status = requirement["status"]

            if status == "PASS":
                total_pass += 1

            elif status == "REVIEW":
                total_review += 1

            elif status == "FAIL":
                total_fail += 1

    print("\nA1 AUTOMATIC EVALUATION")
    print("=" * 50)

    print("Students evaluated:", len(results))
    print("Requirements per student:", len(a1_rules))
    print("Total checks:", len(results) * len(a1_rules))

    print("\nEvaluation results:")
    print("PASS:", total_pass)
    print("FAIL:", total_fail)
    print("REVIEW:", total_review)

    print("\nOutput:", OUTPUT_PATH)
    print("\nEvaluation completed.")


if __name__ == "__main__":
    main()
