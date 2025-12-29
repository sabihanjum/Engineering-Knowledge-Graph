import os
from typing import Optional

try:
    import google.generativeai as genai
except ImportError:  # pragma: no cover
    genai = None


class LLMClient:
    def __init__(self) -> None:
        self.api_key = os.getenv("GEMINI_API_KEY")
        self.enabled = bool(self.api_key and genai)
        if self.enabled:
            genai.configure(api_key=self.api_key)
            self.model = genai.GenerativeModel("gemini-1.5-flash")
        else:
            self.model = None

    def summarize(self, prompt: str) -> Optional[str]:
        if not self.enabled:
            return None
        try:
            resp = self.model.generate_content(prompt)
            return resp.text
        except Exception:
            return None
