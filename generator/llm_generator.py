import os
import requests


DEFAULT_API_URL = "https://api.groq.com/openai/v1/chat/completions"
DEFAULT_MODEL = "openai/gpt-oss-120b"


class LLMGenerator:
    def __init__(self, model_name=None):
        self.model_name = (
            os.getenv("LLM_MODEL")
            or os.getenv("HF_MODEL")
            or model_name
            or DEFAULT_MODEL
        )
        self.api_url = (
            os.getenv("LLM_API_URL")
            or os.getenv("HF_API_URL")
            or DEFAULT_API_URL
        ).strip()
        self.api_key = (
            os.getenv("LLM_API_KEY")
            or os.getenv("GROQ_API_KEY")
            or os.getenv("HF_TOKEN")
            or ""
        ).strip()
        if not self.api_key:
            raise RuntimeError("Set LLM_API_KEY, GROQ_API_KEY, or HF_TOKEN")

    def generate(self, prompt, max_tokens=256, temperature=0.0, multiline=False):
        payload = {
            "model": self.model_name,
            "messages": [
                {
                    "role": "system",
                    "content": "Return only the requested Python code continuation with no explanations or markdown fences.",
                },
                {"role": "user", "content": prompt},
            ],
            "max_completion_tokens": max_tokens,
            "temperature": temperature,
        }

        resp = requests.post(
            self.api_url,
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
            json=payload,
            timeout=60,
        )
        if not resp.ok:
            raise RuntimeError(f"LLM API {resp.status_code}: {resp.text}")

        data = resp.json()
        message = data["choices"][0]["message"]
        generated = (message.get("content") or "").strip()

        if not multiline:
            generated = generated.split("\n")[0].strip()

        return generated