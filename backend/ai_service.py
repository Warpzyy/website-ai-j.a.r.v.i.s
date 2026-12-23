"""Penghubung ke Google Gemini. API key hanya ada di server (environment variable)."""
import logging
import os

from .calculator import calculate
from .common import ValidationError, fmt
from .simulation import simulate

log = logging.getLogger(__name__)

DEFAULT_MODEL = "gemini-3.8-flash"

TASKS = {
    "explain": "Jelaskan hasil probabilitas ini.",
    "interpret": "Berikan interpretasi hasil perhitungan dalam konteks nyata.",
    "concept": "Jelaskan konsep distribusi ini, syarat pemakaiannya, dan arti tiap parameter.",
    "conclude": "Buat rangkuman seluruh hasil (parameter, probabilitas, statistik, dan simulasi bila ada) lalu kesimpulan.",
    "compare": "Bandingkan hasil simulasi dengan teori dan jelaskan mengapa bisa berbeda.",
    "apply": "Berikan tiga contoh penerapan distribusi ini dalam kehidupan sehari-hari.",
    "case": "Rangkum hasil perhitungan menjadi SATU soal studi kasus yang angkanya persis sama dengan data. "
            "Tulis soalnya saja, tanpa jawaban.",
    "discuss": "Rangkum hasil perhitungan menjadi satu soal studi kasus yang angkanya persis sama dengan data, "
               "lalu beri pembahasan langkah demi langkah.",
}

SYSTEM = (
    "Namamu J.A.R.V.I.S, asisten statistika untuk mahasiswa. Jawab dalam bahasa Indonesia yang sederhana. "
    "Angka pada bagian DATA dihitung oleh SciPy dan sudah benar: pakai apa adanya, jangan hitung ulang "
    "atau mengarang angka lain. Jika pertanyaan di luar statistika, tolak dengan sopan. "
    "Tulis rumus sebagai teks biasa (tanpa LaTeX) dan jangan membuat tabel."
)


class AIUnavailable(RuntimeError):
    """AI tidak bisa dipakai. Fitur lain tetap berjalan."""


def is_configured():
    return bool(os.getenv("GEMINI_API_KEY", "").strip())


def build_context(calc, sim):
    lines = [
        f"Distribusi: {calc['name']} ({calc['kind']})",
        "Parameter: " + ", ".join(f"{k} = {fmt(v)}" for k, v in calc["params"].items()),
        f"Hasil: {calc['label']} = {calc['probability_text']} ({calc['percent_text']}%)",
        f"Rumus: {calc['formula']}",
        f"Substitusi: {calc['substitution']}",
        "Langkah: " + " | ".join(calc["steps"]),
        "Statistik: " + ", ".join(f"{k} = {v}" for k, v in calc["stats"].items()),
    ]
    if sim:
        lines.append(
            f"Simulasi {sim['trials']} percobaan: peluang empiris {fmt(sim['empirical_event'])}, "
            f"teori {fmt(sim['theory_event'])}, selisih {fmt(sim['difference'])}; "
            f"rata-rata empiris {fmt(sim['empirical_mean'])} vs teori {fmt(sim['theory_mean'])}."
        )
    else:
        lines.append("Simulasi: belum dijalankan.")
    return "\n".join(lines)


def ask(data):
    task = data.get("task")
    question = str(data.get("question") or "").strip()
    if task != "ask" and task not in TASKS:
        raise ValidationError("Jenis bantuan AI tidak dikenal.")
    if task == "ask" and not question:
        raise ValidationError("Tulis pertanyaanmu terlebih dahulu.")
    if len(question) > 500:
        raise ValidationError("Pertanyaan maksimal 500 karakter.")

    # Hasil dihitung ulang di server supaya angka yang dikirim ke AI pasti asli.
    calc = calculate(data.get("calculation") or {})
    sim_request = data.get("simulation")
    sim = simulate(sim_request) if sim_request else None
    if task == "compare" and not sim:
        raise ValidationError("Jalankan simulasi dulu di menu Simulasi Distribusi.")

    if not is_configured():
        raise AIUnavailable(
            "API key Gemini belum dikonfigurasi. Isi GEMINI_API_KEY di file .env (lokal) "
            "atau di Variables (Railway). Kalkulator, grafik, dan simulasi tetap bisa dipakai."
        )

    instruction = question if task == "ask" else TASKS[task]
    prompt = f"DATA\n{build_context(calc, sim)}\n\nTUGAS\n{instruction}"
    try:
        from google import genai
        from google.genai import types

        client = genai.Client(
            api_key=os.getenv("GEMINI_API_KEY").strip(),
            http_options=types.HttpOptions(timeout=60_000),
        )
        response = client.models.generate_content(
            model=os.getenv("GEMINI_MODEL") or DEFAULT_MODEL,
            contents=prompt,
            config=types.GenerateContentConfig(system_instruction=SYSTEM),
        )
        text = (response.text or "").strip()
    except Exception as error:  # jaringan, kuota, key salah, model tidak ada, dll.
        log.warning("Gemini gagal: %s: %s", type(error).__name__, error)
        code = getattr(error, "code", None)
        reason = {
            400: "Permintaan ditolak. Periksa apakah API key benar.",
            401: "API key tidak valid.",
            403: "API key tidak punya izin.",
            404: "Model tidak ditemukan. Ganti nilai GEMINI_MODEL.",
            429: "Kuota gratis sedang habis. Coba lagi nanti.",
        }.get(code, "Layanan AI tidak bisa dihubungi. Coba lagi sebentar.")
        raise AIUnavailable(reason) from None
    if not text:
        raise AIUnavailable("AI tidak mengembalikan jawaban. Coba lagi.")
    return {"text": text, "based_on": calc["label"], "name": calc["name"]}
