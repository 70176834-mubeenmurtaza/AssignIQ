
import os
import requests

from dotenv import load_dotenv
from src.github_analyzer import extract_github_details

load_dotenv()

GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")

HEADERS = {
    "Authorization": f"Bearer {GITHUB_TOKEN}",
    "Accept": "application/vnd.github+json",
    "X-GitHub-Api-Version": "2022-11-28"
}


def download_submission_files(github_url, student_id):
    """
    Download assignment notebooks, reports and source files.
    Student code is downloaded, never executed.
    """

    try:
        owner, repo = extract_github_details(github_url)

        repo_api = (
            f"https://api.github.com/repos/{owner}/{repo}"
        )

        response = requests.get(
            repo_api,
            headers=HEADERS,
            timeout=20
        )

        response.raise_for_status()

        repo_data = response.json()
        branch = repo_data["default_branch"]

        tree_api = (
            f"https://api.github.com/repos/"
            f"{owner}/{repo}/git/trees/{branch}?recursive=1"
        )

        tree_response = requests.get(
            tree_api,
            headers=HEADERS,
            timeout=30
        )

        tree_response.raise_for_status()

        files = tree_response.json().get("tree", [])

        allowed_extensions = (
            ".ipynb",
            ".pdf",
            ".py",
            ".md",
            ".csv",
            ".txt"
        )

        student_folder = os.path.join(
            "data",
            "submissions",
            str(student_id)
        )

        os.makedirs(student_folder, exist_ok=True)

        downloaded = []
        failed = []

        for item in files:

            if item["type"] != "blob":
                continue

            file_path = item["path"]

            # Ignore unnecessary files
            if ".ipynb_checkpoints/" in file_path:
                continue

            if not file_path.lower().endswith(allowed_extensions):
                continue

            download_url = (
                f"https://raw.githubusercontent.com/"
                f"{owner}/{repo}/{branch}/{file_path}"
            )

            try:
                file_response = requests.get(
                    download_url,
                    timeout=30
                )

                file_response.raise_for_status()

                destination = os.path.join(
                    student_folder,
                    *file_path.split("/")
                )

                os.makedirs(
                    os.path.dirname(destination),
                    exist_ok=True
                )

                with open(destination, "wb") as file:
                    file.write(file_response.content)

                downloaded.append(file_path)

            except requests.exceptions.RequestException:
                failed.append(file_path)

        return {
            "success": True,
            "student_id": student_id,
            "downloaded_count": len(downloaded),
            "failed_count": len(failed),
            "downloaded_files": downloaded,
            "failed_files": failed
        }

    except Exception as error:
        return {
            "success": False,
            "error": str(error)
        }
