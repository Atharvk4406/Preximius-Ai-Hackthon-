import requests

def get_github_repo(repo_full_name: str) -> dict:
    """
    Fetches GitHub repository information (stars, description, language, forks, open issues)
    given 'owner/repo' (e.g. 'torvalds/linux', 'google/gemini-docs', 'fastapi/fastapi').
    """
    if not repo_full_name or not isinstance(repo_full_name, str):
        return {"error": "Repository name must be a string in format 'owner/repo'."}

    repo_clean = repo_full_name.strip()
    if "/" not in repo_clean:
        return {"error": f"Invalid format '{repo_clean}'. Expected 'owner/repo' (e.g. 'torvalds/linux')."}

    url = f"https://api.github.com/repos/{repo_clean}"
    headers = {"User-Agent": "OmniAgent-Hackathon/1.0"}

    try:
        res = requests.get(url, headers=headers, timeout=6)
        if res.status_code == 404:
            return {"error": f"GitHub repository '{repo_clean}' was not found (404).", "repo": repo_clean}
        elif res.status_code != 200:
            return {"error": f"GitHub API returned status code {res.status_code}.", "repo": repo_clean}

        data = res.json()
        return {
            "name": data.get("name"),
            "full_name": data.get("full_name"),
            "owner": data.get("owner", {}).get("login"),
            "description": data.get("description", "No description provided."),
            "stars": data.get("stargazers_count", 0),
            "forks": data.get("forks_count", 0),
            "open_issues": data.get("open_issues_count", 0),
            "language": data.get("language", "Unspecified"),
            "license": data.get("license", {}).get("name") if data.get("license") else "None",
            "html_url": data.get("html_url"),
            "summary": f"Repo: {data.get('full_name')} | Stars: ⭐{data.get('stargazers_count'):,} | Language: {data.get('language')} | Description: {data.get('description')}"
        }
    except requests.exceptions.Timeout:
        return {"error": "GitHub API request timed out.", "repo": repo_clean}
    except requests.exceptions.RequestException as e:
        return {"error": f"Network error connecting to GitHub API: {str(e)}", "repo": repo_clean}
    except Exception as e:
        return {"error": f"Unexpected error: {str(e)}", "repo": repo_clean}
