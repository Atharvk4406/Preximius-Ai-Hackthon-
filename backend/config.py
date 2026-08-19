import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    DEFAULT_MODEL: str = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    PORT: int = int(os.getenv("PORT", "8000"))
    HOST: str = os.getenv("HOST", "127.0.0.1")

    @classmethod
    def set_api_key(cls, key: str):
        cls.GEMINI_API_KEY = key
        os.environ["GEMINI_API_KEY"] = key

    @classmethod
    def get_api_key(cls) -> str:
        key = cls.GEMINI_API_KEY or os.getenv("GEMINI_API_KEY", "")
        # Filter out placeholder keys
        if not key or "YOUR_GEMINI_API_KEY" in key or key.strip() == "":
            return ""
        return key.strip()
