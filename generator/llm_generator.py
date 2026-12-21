import os
from huggingface_hub import InferenceClient


class LLMGenerator:
    def __init__(self, model_name="deepseek-ai/deepseek-coder-1.3b-base"):
        self.model_name = model_name
        token = os.getenv("HF_TOKEN")
        if not token:
            raise RuntimeError("HF_TOKEN environment variable is not set")
        self.client = InferenceClient(model=model_name, token=token)

    def generate(self, prompt, max_tokens=256, temperature=0.0, multiline=False):
        params = {
            "max_new_tokens": max_tokens,
            "return_full_text": False,
        }
        if temperature > 0:
            params["do_sample"] = True
            params["temperature"] = temperature
        else:
            params["do_sample"] = False

        generated = self.client.text_generation(prompt, **params).strip()

        if not multiline:
            generated = generated.split("\n")[0].strip()

        return generated