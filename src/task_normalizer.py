
import pandas as pd


INPUT_FILE = "data/all_students_features.csv"

STANDARDIZED_FILE = "data/standardized_features.csv"
TRAINING_FILE = "data/training_features.csv"
REVIEW_FILE = "data/review_required.csv"


TASK_ALIASES = {
    "A1_Breast_Cancer": "A1_Breast_Cancer",
    "A1_Breast_Cancer_Diagnosis": "A1_Breast_Cancer",
    "A1_Breast_Cancer.ipynb": "A1_Breast_Cancer",
    "A1_pool Breast_Cancer_Diagnosis": "A1_Breast_Cancer",

    "A2_Concrete_Strength": "A2_Concrete_Strength",
    "Task_A2_Concrete": "A2_Concrete_Strength",

    "A3_Dry_Bean": "A3_Dry_Bean",
    "A3_Dry_Bean_Varieties": "A3_Dry_Bean",
    "A3_Dry_Beans": "A3_Dry_Bean",

    "B1_Fake_Job_Postings": "B1_Fake_Job_Postings",
    "B1_Fake_Jobs": "B1_Fake_Job_Postings",
    "B1_pool_Fraud Detection": "B1_Fake_Job_Postings",

    "B2_Wine_Reviews": "B2_Wine_Reviews",
    "B2_Wine_Review_Scores": "B2_Wine_Reviews",
    "B2_Wine_Scores": "B2_Wine_Reviews",

    "B3_Clothing_Reviews": "B3_Clothing_Reviews",
    "B3_Clothing_Review_Ratings": "B3_Clothing_Reviews",
    "B3_Clothing_Ratings": "B3_Clothing_Reviews",
    "B3_Clothing_Reviews_Project": "B3_Clothing_Reviews",
    "Task_B3_Clothing_Reviews": "B3_Clothing_Reviews",

    "C1_English_Urdu_Translation": "C1_English_Urdu_Translation",
    "C1_EN_UR_Translation": "C1_English_Urdu_Translation",
    "C1_En_Ur_Translation": "C1_English_Urdu_Translation",
    "C1_English_to_Urdu_NMT": "C1_English_Urdu_Translation",
    "C1_English_Urdu_MT": "C1_English_Urdu_Translation",
    "C1_English_Urdu_NMT": "C1_English_Urdu_Translation",
    "C1_English_to_Urdu_Translator (1).ipynb": "C1_English_Urdu_Translation",

    "C2_News_Summarisation": "C2_News_Summarisation",
    "C2_XSum_Summarisation": "C2_News_Summarisation",
    "C2_News_Summarization": "C2_News_Summarisation",
    "Task_C2_News_Summarisation": "C2_News_Summarisation",

    "C3_Image_Captioning": "C3_Image_Captioning",
    "C3_Flickr8k_Image_Captioning": "C3_Image_Captioning",
    "C3_Flickr8k_Captioning": "C3_Image_Captioning",
}


def normalize_tasks():

    df = pd.read_csv(INPUT_FILE)

    df["original_task"] = df["task"].astype(str).str.strip()

    df["task"] = df["original_task"].map(TASK_ALIASES)

    df["task"] = df["task"].fillna("REVIEW_REQUIRED")

    # Separate verified and unverified records
    training_df = df[
        df["task"] != "REVIEW_REQUIRED"
    ].copy()

    review_df = df[
        df["task"] == "REVIEW_REQUIRED"
    ].copy()

    # Save all three datasets
    df.to_csv(STANDARDIZED_FILE, index=False)
    training_df.to_csv(TRAINING_FILE, index=False)
    review_df.to_csv(REVIEW_FILE, index=False)

    print("\nTASK DATASET PREPARATION")
    print("=" * 45)

    print("Original records:", len(df))
    print("Verified records:", len(training_df))
    print("Records requiring review:", len(review_df))

    print("\nVerified task counts:")
    print(training_df["task"].value_counts())

    print("\nReview records:")
    if review_df.empty:
        print("None")
    else:
        print(
            review_df[
                ["student_name", "student_id", "original_task"]
            ].to_string(index=False)
        )

    print("\nFILES SAVED:")
    print(STANDARDIZED_FILE)
    print(TRAINING_FILE)
    print(REVIEW_FILE)


if __name__ == "__main__":
    normalize_tasks()
