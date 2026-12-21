import os
from huggingface_hub import InferenceClient


class LLMGenerator:
    def __init__(self, model_name="Qwen/Qwen2.5-Coder-7B-Instruct"):
        self.model_name = model_name
        token = os.getenv("HF_TOKEN")
        if not token:
            raise RuntimeError("HF_TOKEN environment variable is not set")
        self.client = InferenceClient(token=token)

    def generate(self, prompt, max_tokens=256, temperature=0.0, multiline=False):
        params = {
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
            params["temperature"] = temperature

        response = self.client.chat.completions.create(**params)
        generated = (response.choices[0].message.content or "").strip()

        if not multiline:
            generated = generated.split("\n")[0].strip()

        return generated