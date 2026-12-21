import os
import requests


class LLMGenerator:
    def __init__(self, model_name="Qwen/Qwen2.5-Coder-7B-Instruct"):
        self.model_name = os.getenv("HF_MODEL", model_name)
        self.token = os.getenv("HF_TOKEN")
        if not self.token:
            raise RuntimeError("HF_TOKEN environment variable is not set")
        self.url = "https://router.huggingface.co/v1/chat/completions"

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
            "max_tokens": max_tokens,
        }
        if temperature > 0:
            payload["temperature"] = temperature

        resp = requests.post(
            self.url,
            headers={
                "Authorization": f"Bearer {self.token}",
                "Content-Type": "application/json",
            },
            json=payload,
            timeout=60,
        )
        if not resp.ok:
            raise RuntimeError(f"HF router {resp.status_code}: {resp.text}")

        data = resp.json()
        generated = (data["choices"][0]["message"]["content"] or "").strip()

        if not multiline:
            generated = generated.split("\n")[0].strip()

        return generated