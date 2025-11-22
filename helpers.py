import requests
import openai
from flask import redirect,session
from functools import wraps
import os
from dotenv import load_dotenv



# Load environment variables from .env
load_dotenv()

# Set API key from .env
openai.api_key = os.getenv("OPENAI_API_KEY")
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

def login_required(f):
    """
    Decorate routes to require login.

    https://flask.palletsprojects.com/en/latest/patterns/viewdecorators/
    """

    @wraps(f)
    def decorated_function(*args, **kwargs):
        if session.get("user_id") is None:
            return redirect("/login")
        return f(*args, **kwargs)

    return decorated_function


def compute_hash(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()

def call_llm(text: str) -> str:
    """
    Call the LLM and return a short explanation string.
    Keeps temperature low and tokens limited to control cost.
    """
    system_prompt = (
        "You are a concise cybersecurity assistant. Given a user message, "
        "list the main reasons it might be a phishing or scam attempt (3 bullets max) "
        "and provide 2 short recommended actions. Keep it factual and concise."
    )
    user_prompt = f"Analyze this message and explain why it may be a scam or phishing attempt:\n\n\"{text}\""

    try:
        resp = openai.ChatCompletion.create(
            model=LLM_MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            max_tokens=LLM_MAX_TOKENS,
            temperature=LLM_TEMPERATURE,
            n=1
        )
        # Extract content
        explanation = resp["choices"][0]["message"]["content"].strip()
        return explanation
    except Exception as e:
        # Return a helpful fallback message or re-raise / log as you prefer
        print("LLM call failed:", e)
        return "AI explanation failed. Please try again later."

import json

def ai_analysis_openai(text):
    try:
        response = openai.ChatCompletion.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are an AI spam and phishing detector. "
                        "Always respond in JSON with the following fields: "
                        "is_spam (true/false), label ('Spam' or 'Safe'), "
                        "confidence (0-100), reason (short explanation), "
                        "risk_level ('Low', 'Medium', 'High')."
                    )
                },
                {
                    "role": "user",
                    "content": f"Analyze this message: {text}"
                }
            ],
            max_tokens=300,
            temperature=0
        )

        content = response.choices[0].message["content"]

        # Try to parse JSON, fallback to plain text
        try:
            return json.loads(content)
        except json.JSONDecodeError:
            return {"raw_response": content}

    except Exception as e:
        return {"error": str(e)}


def ai_analysis(user_message):
    try:
        headers = {
            "Authorization": f"Bearer {OPENROUTER_API_KEY}",
            "Content-Type": "application/json",
        }
        data = {
            "model": "openai/gpt-4o-mini",  # Can switch to other models
            "messages": [
                {"role": "system", "content": "You are a spam and phishing detector. Classify the message as Spam or Safe and explain why. Limit your response to 200 words"},
                {"role": "user", "content": user_message}
            ],
            "max_tokens": 200
        }

        response = requests.post("https://openrouter.ai/api/v1/chat/completions",
                                 headers=headers, json=data)

        if response.status_code == 200:
            result = response.json()
            return result["choices"][0]["message"]["content"].strip()
        else:
            return f"Error: {response.text}"

    except Exception as e:
        return {"error": str(e)}
