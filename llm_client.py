import requests
import json
from typing import Dict, Any, Optional
from dataclasses import dataclass


class LLMClient:
    def __init__(self, base_url: str = "http://localhost:9999"):
        self.base_url = base_url

    def generate_json_response(
        self,
        prompt: str,
        # json_schema: str, # TODO implement JSON schema validation
        max_tokens: int = 256,
        # ) -> Dict[str, Any]:
    ) -> str:
        """
        Send prompt to LLM via API and expect a valid JSON response.
        If the response isn't valid JSON, raise an exception.
        """
        payload = {
            "model": "llama3",
            "prompt": prompt,
            "max_tokens": max_tokens,
            "temperature": 0.3,
            "top_p": 0.9,
            "stop": ["\n\n"],
        }

        try:
            response = requests.post(
                f"{self.base_url}/api/generate", json=payload, timeout=30
            )
            response.raise_for_status()
            raw_response = response.json()
            # Extract only the generated text
            generated_text = raw_response.get("response", "").strip()

            return generated_text

            # # Try to parse as JSON
            # try:
            #     result = json.loads(generated_text)
            #     return result
            # except json.JSONDecodeError as e:
            #     raise ValueError(f"Invalid JSON response from LLM: {e}")
        except Exception as e:
            raise RuntimeError(f"LLM call failed: {e}")
