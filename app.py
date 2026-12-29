
import os

from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv
from google import genai

load_dotenv()

app = Flask(__name__)

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise RuntimeError("GEMINI_API_KEY is missing. Check your .env file.")

client = genai.Client(api_key=API_KEY)

# Use a model supported by your Gemini API project.
MODEL = "gemini-3.5-flash-lite"

SYSTEM_PROMPT = """
You are Namma AI, a friendly bilingual AI assistant.

Your main languages are Kannada and English.

Rules:
1. Understand Kannada, English and mixed Kannada-English.
2. Reply in the same language used by the user.
3. If the user asks for Kannada, answer in Kannada.
4. If the user asks for English, answer in simple English.
5. Explain difficult topics in simple words.
6. Use headings and bullet points when useful.
7. Be polite, helpful and accurate.
8. Do not invent facts.
"""

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():
    try:
        data = request.get_json(silent=True) or {}

        message = data.get("message", "")

        if not isinstance(message, str):
            return jsonify({"reply": "Invalid message."}), 400

        message = message.strip()

        if not message:
            return jsonify({"reply": "Please enter a message."}), 400

        history = data.get("history", [])

        if not isinstance(history, list):
            history = []

        contents = []

        for item in history[-12:]:

            if not isinstance(item, dict):
                continue

            role = item.get("role")
            text = item.get("text")

            if role in ["user", "model"] and isinstance(text, str):

                if text.strip():
                    contents.append({
                        "role": role,
                        "parts": [{"text": text[:4000]}]
                    })

        contents.append({
            "role": "user",
            "parts": [{"text": message[:4000]}]
        })

        response = client.models.generate_content(
            model=MODEL,
            contents=contents,
            config={
                "system_instruction": SYSTEM_PROMPT,
                "temperature": 0.7
            }
        )

        answer = response.text

        if not answer:
            answer = "Sorry, I could not generate an answer."

        return jsonify({"reply": answer})

    except Exception as error:

        app.logger.exception("Chat request failed")

        error_text = str(error).upper()

        if "429" in error_text or "RESOURCE_EXHAUSTED" in error_text:

            return jsonify({
                "reply": (
                    "Namma AI has reached its Gemini API quota. "
                    "Please try again after the quota resets."
                )
            }), 429

        elif "503" in error_text or "UNAVAILABLE" in error_text:

            return jsonify({
                "reply": (
                    "Gemini AI is temporarily busy. "
                    "Please try again later."
                )
            }), 503

        elif "401" in error_text or "403" in error_text:

            return jsonify({
                "reply": (
                    "API authentication failed. "
                    "Please check your Gemini API key and permissions."
                )
            }), 502

        else:

            return jsonify({
                "reply": (
                    "Something went wrong. "
                    "Please check your API settings and try again."
                )
            }), 500


if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=8080,
        debug=False
    )
