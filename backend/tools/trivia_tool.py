import requests
import random

_FALLBACK_JOKES = [
    {"setup": "Why do programmers prefer dark mode?", "punchline": "Because light attracts bugs!"},
    {"setup": "There are 10 types of people in the world:", "punchline": "Those who understand binary, and those who don't."},
    {"setup": "Why did the AI agent cross the road?", "punchline": "To optimize the loss function on the other side!"},
    {"setup": "How many developers does it take to change a lightbulb?", "punchline": "None, it's a hardware problem."}
]

def get_random_joke_or_trivia(category: str = "joke") -> dict:
    """
    Fetches a fun programming joke or trivia fact.
    Uses Official Joke API with graceful local fallback.
    """
    cat = category.lower().strip() if category else "joke"

    url = "https://official-joke-api.appspot.com/random_joke"
    try:
        res = requests.get(url, timeout=4)
        if res.status_code == 200:
            data = res.json()
            return {
                "category": data.get("type", "general"),
                "setup": data.get("setup"),
                "punchline": data.get("punchline"),
                "joke": f"{data.get('setup')} — {data.get('punchline')}"
            }
    except Exception:
        pass

    # Curated fallback
    chosen = random.choice(_FALLBACK_JOKES)
    return {
        "category": "programming",
        "setup": chosen["setup"],
        "punchline": chosen["punchline"],
        "joke": f"{chosen['setup']} — {chosen['punchline']}"
    }
