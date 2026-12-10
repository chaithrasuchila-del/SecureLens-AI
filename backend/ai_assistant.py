
import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

client = genai.Client(api_key=API_KEY) if API_KEY else None


def explain_vulnerability(code, issue_name, description):

    if not client:
        return "Gemini API key not found. Check your .env file."

    try:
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

        response = client.models.generate_content(
           model="gemini-3.5-flash-lite",
            contents=prompt
        )

        return response.text or "Gemini returned an empty response."

    except Exception as error:
        print("GEMINI ERROR:", repr(error))
        return "Gemini AI temporarily unavailable. Check terminal."
