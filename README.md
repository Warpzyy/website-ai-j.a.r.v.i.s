# PROBSTAT LAB

Explore Probability, Understand Statistics.

Aplikasi web belajar 8 distribusi probabilitas: kalkulator, grafik, simulasi, materi, dan asisten AI (Gemini).

Untuk memahami kodenya, baca **PANDUAN_FRONTEND.md**.

## 1. Menjalankan di Windows PowerShell

Perlu Python 3.10 ke atas (saat memasang, centang "Add Python to PATH"). Ekstrak ZIP, buka folder `probstat-lab` di VS Code, lalu buka Terminal:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```

Buka http://127.0.0.1:5000. Hentikan dengan `Ctrl+C`.

Jika `Activate.ps1` ditolak, jalankan sekali:
`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`

Catatan: grafik memakai Plotly dari CDN, jadi browser perlu internet.

## 2. Mengatur Gemini API key

1. Buka https://aistudio.google.com/apikey lalu buat API key.
2. Salin file contoh: `Copy-Item .env.example .env`
3. Isi di file `.env`: `GEMINI_API_KEY=key_kamu`
4. Matikan server (`Ctrl+C`) lalu jalankan lagi.

Jika muncul "Model tidak ditemukan", ganti `GEMINI_MODEL` dengan nama model Flash yang tampil di AI Studio.

Paket gratis Gemini dapat memakai data kiriman untuk meningkatkan produk Google, jadi jangan menulis data pribadi di kolom pertanyaan.

## 3. Menguji di laptop

```powershell
pip install pytest
python -m pytest -q
```

Hasil yang diharapkan: semua tes `passed`. Tes tidak memanggil Gemini asli, jadi **coba sendiri** menu AI setelah mengisi API key.

Cek manual:

| Input | Hasil |
|---|---|
| Binomial n=6, p=0,25, P(X=2) | 0.29663086 |
| Poisson λ=5, P(X=2) | 0.08422434 |
| Hipergeometrik N=20, K=8, n=5, P(X=3) | 0.23839009 |
| Normal μ=4200, σ=225, P(3900≤X≤4600) | 0.8710686 |
| Uniform a=70, b=90, P(75≤X≤85) | 0.5 |

## 4. Membuat repository GitHub dan push

1. Pasang Git, lalu buat repository **kosong** di https://github.com/new (tanpa README).
2. Di terminal folder proyek:

```powershell
git init
git add .
git status          # pastikan .env TIDAK ada di daftar
git commit -m "PROBSTAT LAB"
git branch -M main
git remote add origin https://github.com/USERNAME/probstat-lab.git
git push -u origin main
```

## 5. Deploy ke Railway

1. Masuk https://railway.com dengan akun GitHub.
2. **New Project → Deploy from GitHub repo** → pilih `probstat-lab`.
3. Buka service → **Variables** → tambahkan `GEMINI_API_KEY` (dan `GEMINI_MODEL` bila perlu).
4. Railway membaca `requirements.txt` dan `Procfile` untuk build dan start.
5. **Settings → Networking → Generate Domain**.
6. Jika gagal, baca **Deployments → View logs**.

Cek biaya dan batas paket gratis di https://railway.com/pricing sebelum deploy, karena bisa berubah.

## 6. Menguji aplikasi online

- Semua menu bisa dibuka, termasuk dari HP.
- Kelima contoh pada tabel di atas menghasilkan angka yang sama.
- Simulasi berjalan.
- "Buat soal studi kasus" di menu AI menghasilkan soal.

## Struktur

```
app.py                  server dan API
backend/distributions/  satu file per distribusi
backend/calculator.py   probabilitas, langkah, data grafik
backend/simulation.py   sampel acak
backend/ai_service.py   Gemini
backend/guide.py        materi panduan
backend/common.py       validasi input
templates/index.html    struktur halaman
static/css/style.css    tampilan
static/js/*.js          interaksi
tests/test_app.py       pengujian otomatis
```

**Jangan pernah mengunggah `.env` atau API key ke GitHub.** Kalau terlanjur, hapus key itu di AI Studio dan buat yang baru.
