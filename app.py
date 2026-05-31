from flask import Flask, render_template, jsonify
import json
import os

app = Flask(__name__)


def load_rezervasyonlar(dosya_adi="rezervasyonlar.json"):
    try:
        with open(dosya_adi, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []


@app.route("/")
def index():
    # index.html will fetch data from the API endpoint for live updates
    return render_template("index.html")


@app.route("/api/rezervasyonlar")
def api_rezervasyonlar():
    items = load_rezervasyonlar()
    return jsonify(items)


@app.route("/raw")
def raw_file():
    # Return the raw JSON file contents (for quick inspection)
    path = os.path.join(os.path.dirname(__file__), "rezervasyonlar.json")
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception:
        data = []
    return jsonify(data)


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
