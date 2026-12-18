
A1_RULES = [
    {
        "id": "A1-01",
        "category": "dataset",
        "requirement": "Correct Breast Cancer Wisconsin dataset",
        "expected": "569 samples, 30 features, binary target",
        "evidence": ["dataset loading code", "dataset shape", "target information"],
        "verification": "dataset_metadata",
        "rubric_section": "dataset"
    },
    {
        "id": "A1-02",
        "category": "dataset",
        "requirement": "Correct class distribution",
        "expected": "212 malignant and 357 benign samples",
        "evidence": ["class counts", "class distribution table or plot"],
        "verification": "class_distribution",
        "rubric_section": "dataset"
    },
    {
        "id": "A1-03",
        "category": "eda",
        "requirement": "Exploratory data analysis",
        "expected": "Summary statistics table",
        "evidence": ["describe output", "summary statistics table"],
        "verification": "notebook_output",
        "rubric_section": "dataset"
    },
    {
        "id": "A1-04",
        "category": "eda",
        "requirement": "Correlation heatmap",
        "expected": "Feature correlation heatmap",
        "evidence": ["heatmap code", "heatmap output or saved figure"],
        "verification": "code_and_output",
        "rubric_section": "dataset"
    },
    {
        "id": "A1-05",
        "category": "eda",
        "requirement": "Identify highly correlated features",
        "expected": "Discuss groups such as radius, perimeter and area",
        "evidence": ["correlation analysis", "written interpretation"],
        "verification": "code_and_report",
        "rubric_section": "analysis"
    },
    {
        "id": "A1-06",
        "category": "data_splitting",
        "requirement": "Stratified train-test split",
        "expected": "80% training and 20% testing",
        "evidence": ["train_test_split code", "test and train sizes"],
        "verification": "code_and_output",
        "rubric_section": "methodology"
    },
    {
        "id": "A1-07",
        "category": "reproducibility",
        "requirement": "Fixed random seed",
        "expected": "A fixed random_state or equivalent seed",
        "evidence": ["random_state parameter", "seed configuration"],
        "verification": "static_code_check",
        "rubric_section": "implementation_reproducibility"
    },
    {
        "id": "A1-08",
        "category": "preprocessing",
        "requirement": "Scaling inside a Pipeline",
        "expected": "Scaler fitted only on training data",
        "evidence": ["Pipeline code", "scaler and model steps"],
        "verification": "pipeline_analysis",
        "rubric_section": "methodology"
    },
    {
        "id": "A1-09",
        "category": "models",
        "requirement": "At least three classification models",
        "expected": "Logistic Regression, SVM (RBF) or K-NN, and Random Forest or Gradient Boosting",
        "evidence": ["model initialization", "model training code"],
        "verification": "model_implementation",
        "rubric_section": "methodology"
    },
    {
        "id": "A1-10",
        "category": "hyperparameter_tuning",
        "requirement": "Tune at least two models",
        "expected": "GridSearchCV or RandomizedSearchCV",
        "evidence": ["search configuration", "parameter grids", "best parameters"],
        "verification": "code_and_output",
        "rubric_section": "methodology"
    },
    {
        "id": "A1-11",
        "category": "hyperparameter_tuning",
        "requirement": "Five-fold stratified cross-validation",
        "expected": "5-fold StratifiedKFold on training data only",
        "evidence": ["StratifiedKFold configuration", "CV results"],
        "verification": "code_and_output",
        "rubric_section": "methodology"
    },
    {
        "id": "A1-12",
        "category": "evaluation",
        "requirement": "Final evaluation on test set",
        "expected": "Final models evaluated on held-out test data",
        "evidence": ["test predictions", "evaluation code"],
        "verification": "code_and_output",
        "rubric_section": "results"
    },
    {
        "id": "A1-13",
        "category": "evaluation_metrics",
        "requirement": "Classification performance metrics",
        "expected": "Accuracy, precision, recall, F1 and ROC-AUC",
        "evidence": ["metric calculations", "results table"],
        "verification": "code_and_output",
        "rubric_section": "results"
    },
    {
        "id": "A1-14",
        "category": "evaluation",
        "requirement": "Confusion matrix and ROC curve",
        "expected": "Both visual evaluations",
        "evidence": ["confusion matrix", "ROC curve"],
        "verification": "code_and_output",
        "rubric_section": "results"
    },
    {
        "id": "A1-15",
        "category": "evaluation",
        "requirement": "Cross-validation mean and standard deviation",
        "expected": "CV mean ± standard deviation",
        "evidence": ["cross-validation scores", "mean and std"],
        "verification": "code_and_output",
        "rubric_section": "results"
    },
    {
        "id": "A1-16",
        "category": "threshold_study",
        "requirement": "Threshold adjustment for malignant recall",
        "expected": "Best model threshold adjusted to achieve recall >= 0.95",
        "evidence": ["threshold selection code", "malignant recall result"],
        "verification": "code_and_output",
        "rubric_section": "analysis"
    },
    {
        "id": "A1-17",
        "category": "threshold_study",
        "requirement": "Precision cost of threshold adjustment",
        "expected": "Report precision before and after threshold adjustment",
        "evidence": ["precision comparison", "threshold analysis"],
        "verification": "results_and_report",
        "rubric_section": "analysis"
    },
    {
        "id": "A1-18",
        "category": "analysis",
        "requirement": "Explain model selection and accuracy limitation",
        "expected": "Identify best model and explain why accuracy alone is misleading",
        "evidence": ["written model comparison", "analysis in report"],
        "verification": "report_analysis",
        "rubric_section": "analysis"
    },
    {
        "id": "A1-19",
        "category": "analysis",
        "requirement": "Explain threshold effects",
        "expected": "Discuss false negatives and false positives",
        "evidence": ["threshold discussion", "confusion matrix comparison"],
        "verification": "report_analysis",
        "rubric_section": "analysis"
    },
    {
        "id": "A1-20",
        "category": "analysis",
        "requirement": "Feature importance and correlation impact",
        "expected": "Discuss important features and effect of dropping correlated features",
        "evidence": ["coefficients or feature importances", "comparison of model performance"],
        "verification": "code_and_report",
        "rubric_section": "analysis"
    }
]


if __name__ == "__main__":

    print("\nA1 REQUIREMENT RULES")
    print("=" * 50)

    print("Total requirements:", len(A1_RULES))

    for rule in A1_RULES:
        print(
            rule["id"],
            "|",
            rule["category"],
            "|",
            rule["requirement"]
        )

    print("\nValidation completed.")
