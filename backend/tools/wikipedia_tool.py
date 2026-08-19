import requests
from urllib.parse import quote

def get_wikipedia_summary(topic: str) -> dict:
    """
    Fetches a concise summary of any topic from Wikipedia REST API.
    Does not require any API key.
    """
    if not topic or not isinstance(topic, str) or not topic.strip():
        return {"error": "Topic must be a non-empty string."}

    topic_clean = topic.strip()
    encoded_topic = quote(topic_clean.replace(" ", "_"))
    url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{encoded_topic}"
    headers = {"User-Agent": "OmniAgent-Hackathon/1.0 (edu-agent)"}

    try:
        res = requests.get(url, headers=headers, timeout=6)
        if res.status_code == 404:
            return {"error": f"No Wikipedia article found for '{topic_clean}'.", "topic": topic_clean}
        elif res.status_code != 200:
            return {"error": f"Wikipedia API returned status code {res.status_code}.", "topic": topic_clean}

        data = res.json()
        title = data.get("title", topic_clean)
        extract = data.get("extract", "No summary available.")
        page_url = data.get("content_urls", {}).get("desktop", {}).get("page", f"https://en.wikipedia.org/wiki/{encoded_topic}")
        thumbnail = data.get("thumbnail", {}).get("source")

        return {
            "title": title,
            "topic": title,
            "summary": extract,
            "url": page_url,
            "thumbnail": thumbnail,
            "description": data.get("description", ""),
            "formatted": f"📚 **{title}**\n\n{extract}\n\n🔗 [Read full article on Wikipedia]({page_url})"
        }
    except requests.exceptions.Timeout:
        return {"error": "Wikipedia API request timed out.", "topic": topic_clean}
    except requests.exceptions.RequestException as e:
        return {"error": f"Network error connecting to Wikipedia: {str(e)}", "topic": topic_clean}
    except Exception as e:
        return {"error": f"Unexpected error: {str(e)}", "topic": topic_clean}
