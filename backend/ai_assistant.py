
import os
import time
from dotenv import load_dotenv
from google import genai

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

client = genai.Client(api_key=API_KEY) if API_KEY else None

MODEL_NAME = "gemini-3.5-flash-lite"


def explain_vulnerability(code, issue_name, description):

    if not client:
        return "Gemini API key not found. Check your .env file."

    prompt = f"""
You are a cybersecurity expert.

Explain this vulnerability in simple language.

Vulnerability: {issue_name}
Description: {description}

Vulnerable code:
{code}

Include:
1. Why this is dangerous.
2. How an attacker could misuse it.
3. A secure code example to fix it.
"""

    for attempt in range(3):
        try:
            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=prompt
            )

            return response.text or "Gemini returned an empty response."

        except Exception as error:
            print(f"GEMINI ATTEMPT {attempt + 1} ERROR:", repr(error))

            if attempt < 2:
                time.sleep(2 ** (attempt + 1))

    return "Gemini AI is temporarily unavailable. Please try again later."
