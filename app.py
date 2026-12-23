"""Server Flask PROBSTAT LAB: menyajikan halaman dan menyediakan API."""
import os
import time
from collections import defaultdict, deque

from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request
from werkzeug.exceptions import HTTPException

from backend import ai_service
from backend.calculator import calculate
from backend.common import ValidationError
from backend.distributions import MODULES
from backend.guide import GUIDE
from backend.simulation import simulate

load_dotenv()  # membaca file .env saat dijalankan di laptop

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 20 * 1024

# Pembatas sederhana agar kuota Gemini tidak dihabiskan orang lain
AI_LIMIT, AI_WINDOW = 8, 60
_ai_hits = defaultdict(deque)


def _too_many_ai_requests():
    now = time.time()
    hits = _ai_hits[request.remote_addr]
    while hits and now - hits[0] > AI_WINDOW:
        hits.popleft()
    if len(hits) >= AI_LIMIT:
        return True
    hits.append(now)
    return False


def _body():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        raise ValidationError("Format permintaan tidak valid.")
    return data


@app.get("/")
def index():
    return render_template("index.html")


@app.get("/api/meta")
def meta():
    return jsonify(distributions=[m.INFO for m in MODULES], guide=GUIDE, ai_ready=ai_service.is_configured())


@app.post("/api/calculate")
def api_calculate():
    return jsonify(calculate(_body()))


@app.post("/api/simulate")
def api_simulate():
    return jsonify(simulate(_body()))


@app.post("/api/ai")
def api_ai():
    if _too_many_ai_requests():
        return jsonify(error="Terlalu banyak permintaan AI. Tunggu satu menit."), 429
    return jsonify(ai_service.ask(_body()))


@app.errorhandler(ValidationError)
def handle_validation(error):
    return jsonify(error=str(error)), 400


@app.errorhandler(ai_service.AIUnavailable)
def handle_ai(error):
    return jsonify(error=str(error)), 503


@app.errorhandler(OverflowError)
def handle_overflow(error):
    return jsonify(error="Angka terlalu besar untuk dihitung. Perkecil parameternya."), 400


@app.errorhandler(Exception)
def handle_unexpected(error):
    if isinstance(error, HTTPException):
        return error
    app.logger.exception("Error tak terduga")
    return jsonify(error="Terjadi kesalahan di server."), 500


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.getenv("PORT", 5000)), debug=os.getenv("FLASK_DEBUG") == "1")
