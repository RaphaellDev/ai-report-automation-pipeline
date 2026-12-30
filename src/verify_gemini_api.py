# -*- coding: utf-8 -*-
"""Quick connectivity check for the Google Gemini API."""

import os

from dotenv import load_dotenv
from google import genai


def verify_gemini_connection() -> None:
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise EnvironmentError(
            "GEMINI_API_KEY is missing. Copy .env.example to .env and add your key."
        )

    client = genai.Client(api_key=api_key)
    model_name = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")

    print(f"[CHECK] Testing connection to Gemini model '{model_name}'...")
    response = client.models.generate_content(
        model=model_name,
        contents="Respond with 'OK' followed by a short 10-word status confirmation.",
    )
    print("[CHECK] API Response:")
    print(response.text)


if __name__ == "__main__":
    verify_gemini_connection()
