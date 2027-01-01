import os
import requests
from flask import Flask, request, jsonify, send_from_directory

app = Flask(__name__)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

MODELS = ["gemini-2.5-flash", "gemini-2.0-flash"]


def call_gemini(api_key, system_prompt, user_prompt):
    last_error = "Nieznany błąd API"
    payload = {
        "system_instruction": {"parts": [{"text": system_prompt}]},
        "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
        "generationConfig": {"temperature": 0.8}
    }

    for model in MODELS:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
        try:
            res = requests.post(url, json=payload, timeout=28)
            data = res.json()
            if res.status_code == 200:
                text = data["candidates"][0]["content"]["parts"][0]["text"]
                return True, text
            msg = data.get("error", {}).get("message", f"HTTP {res.status_code}")
            if res.status_code == 404:
                last_error = msg
                continue
            return False, msg
        except Exception as e:
            last_error = str(e)

    return False, last_error


@app.route("/")
def home():
    return send_from_directory(BASE_DIR, "index.html")


@app.route("/api/status")
def status():
    return jsonify({"has_server_key": bool(os.environ.get("GEMINI_API_KEY"))})


@app.route("/api/agent", methods=["POST"])
def run_agent():
    data = request.get_json(force=True)
    api_key = (data.get("api_key") or os.environ.get("GEMINI_API_KEY") or "").strip()
    system_prompt = data.get("system_prompt", "").strip()
    user_prompt = data.get("user_prompt", "").strip()

    if not api_key:
        return jsonify({"ok": False, "error": "Brak klucza API! Wklej darmowy klucz z Google AI Studio."}), 400
    if not user_prompt:
        return jsonify({"ok": False, "error": "Wpisz najpierw temat zadania."}), 400

    ok, result = call_gemini(api_key, system_prompt, user_prompt)
    if not ok:
        return jsonify({"ok": False, "error": result}), 500
    return jsonify({"ok": True, "output": result})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
