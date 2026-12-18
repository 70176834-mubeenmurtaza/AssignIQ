
import os
import requests

from dotenv import load_dotenv
from urllib.parse import urlparse, quote

# Load private token from .env file
load_dotenv()

GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")


def extract_github_details(github_url):
    """Extract owner and repository name from a GitHub URL."""

    parsed_url = urlparse(github_url.strip())

    if parsed_url.netloc.lower() not in [
        "github.com",
        "www.github.com"
    ]:
        raise ValueError("This is not a valid GitHub URL.")

    parts = parsed_url.path.strip("/").split("/")

    if len(parts) < 2:
        raise ValueError("Repository URL is incomplete.")

    owner = parts[0]
    repo = parts[1].removesuffix(".git")

    return owner, repo


def analyze_repository(github_url):
    """Analyze a public GitHub repository using authenticated API."""

    try:
        if not GITHUB_TOKEN:
            return {
                "success": False,
                "error": "GitHub token not found. Check your .env file."
            }

        owner, repo = extract_github_details(github_url)

        headers = {
            "Authorization": f"Bearer {GITHUB_TOKEN}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28"
        }

        api_url = (
            f"https://api.github.com/repos/{owner}/{repo}"
        )

        response = requests.get(
            api_url,
            headers=headers,
            timeout=20
        )

        if response.status_code == 404:
            return {
                "success": False,
                "error": "Repository not found or not publicly accessible."
            }

        if response.status_code == 403:
            return {
                "success": False,
                "error": "GitHub API limit or access restriction. Check rate limit."
            }

        response.raise_for_status()

        repo_data = response.json()

        branch = repo_data["default_branch"]

        encoded_branch = quote(branch, safe="")

        tree_url = (
            f"https://api.github.com/repos/"
            f"{owner}/{repo}/git/trees/{encoded_branch}?recursive=1"
        )

        tree_response = requests.get(
            tree_url,
            headers=headers,
            timeout=30
        )

        if tree_response.status_code == 403:
            return {
                "success": False,
                "error": "GitHub API limit or access restriction while reading files."
            }

        tree_response.raise_for_status()

        tree_data = tree_response.json()

        files = [
            item["path"]
            for item in tree_data.get("tree", [])
            if item["type"] == "blob"
        ]

        return {
            "success": True,
            "name": repo_data["name"],
            "owner": owner,
            "description": repo_data.get("description"),
            "branch": branch,
            "stars": repo_data["stargazers_count"],
            "total_files": len(files),
            "files": files,
            "truncated": tree_data.get("truncated", False)
        }

    except requests.exceptions.RequestException as error:
        return {
            "success": False,
            "error": f"GitHub connection error: {error}"
        }

    except (ValueError, KeyError, IndexError) as error:
        return {
            "success": False,
            "error": str(error)
        }
