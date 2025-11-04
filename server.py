import os
from dotenv import load_dotenv
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from openai import OpenAI
from prompts import SYSTEM_PROMPT
import logging

load_dotenv()
# Prefer the OpenRouter-specific name, but fall back to OPENAI_API_KEY for flexibility.
API_KEY = os.getenv("OPENROUTER_API_KEY") or os.getenv("OPENAI_API_KEY")

if not API_KEY:
    # Fail fast with a helpful message so container logs make the problem obvious.
    raise RuntimeError(
        "Missing API key: set OPENROUTER_API_KEY (preferred) or OPENAI_API_KEY in the environment. "
        "Do not bake keys into images; pass via --env-file .env or -e when running the container.")

client = OpenAI(base_url="https://openrouter.ai/api/v1", api_key=API_KEY)

# Emit a short, non-secret startup log so container logs show readiness steps.
logging.basicConfig(level=logging.INFO)
logging.getLogger("openai").setLevel(logging.WARNING)
app_logger = logging.getLogger("kelly_server")
app_logger.info("API key present in environment; initializing OpenRouter client.")

app = Flask(__name__, static_folder="frontend", static_url_path="")
CORS(app)


@app.route("/", methods=["GET"])
def index():
    return send_from_directory("frontend", "index.html")


@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.get_json(force=True)
    message = data.get("message", "")
    history = data.get("history", [])  # optional list of dicts {role, content}

    # Build messages for the model
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    # append history if provided
    for entry in history:
        if isinstance(entry, dict) and entry.get("role") and entry.get("content"):
            messages.append({"role": entry.get("role"), "content": entry.get("content")})

    messages.append({"role": "user", "content": message})

    try:
        resp = client.chat.completions.create(
            model="mistralai/mistral-7b-instruct",
            messages=messages,
            temperature=0.8,
            max_tokens=400,
        )
        output = resp.choices[0].message.content
        return jsonify({"reply": output})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/frontend/<path:path>", methods=["GET"])
def serve_static(path):
    return send_from_directory("frontend", path)


@app.route("/health", methods=["GET"])
def health():
    """Lightweight health endpoint for Docker HEALTHCHECK and readiness checks."""
    return jsonify({"status": "ok"}), 200


if __name__ == "__main__":
    # Bind to 0.0.0.0 so Docker and remote checks can reach the server.
    # Keep debug=False for production-like runs; set to True locally if you need auto-reload.
    app.run(host="0.0.0.0", port=8000, debug=False)
