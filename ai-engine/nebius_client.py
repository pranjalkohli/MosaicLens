import json
import os
import re

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()


class NebiusClient:

    def __init__(self):
        mode = os.getenv("USE_MOCK_LLM", "true").strip().lower()
        if mode not in ("true", "false"):
            raise ValueError(f"USE_MOCK_LLM must be true or false, got {mode!r}")
        self.use_mock = mode == "true"

        self.api_key = os.getenv("NEBIUS_API_KEY")
        self.base_url = os.getenv("NEBIUS_BASE_URL")
        self.model = os.getenv("NEBIUS_MODEL")
        self.client = None

        if not self.use_mock:
            missing = [
                name for name, value in {
                    "NEBIUS_API_KEY": self.api_key,
                    "NEBIUS_BASE_URL": self.base_url,
                    "NEBIUS_MODEL": self.model,
                }.items() if not value
            ]
            if missing:
                raise ValueError(f"Missing settings: {', '.join(missing)}")

            self.client = OpenAI(api_key=self.api_key, base_url=self.base_url)

    def generate_json(self, system_prompt, user_prompt, mock_response):
        if self.use_mock:
            print("Using mock AI response.")
            return mock_response

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system",
                     "content": f"{system_prompt}\nRespond only with a valid JSON object."},
                    {"role": "user", "content": user_prompt},
                ],
                temperature=0.1,
                response_format={"type": "json_object"},
            )
        except Exception as error:
            raise RuntimeError(f"Nebius API error: {error}") from error

        content = response.choices[0].message.content
        if not content:
            raise ValueError(
                f"Empty response (finish_reason={response.choices[0].finish_reason})"
            )

        # Remove reasoning blocks and Markdown fences
        cleaned = re.sub(r"<think>.*?</think>", "", content, flags=re.DOTALL).strip()
        cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", cleaned)

        try:
            return json.loads(cleaned)
        except json.JSONDecodeError as error:
            raise ValueError(f"Invalid JSON from Nebius: {content[:300]!r}") from error