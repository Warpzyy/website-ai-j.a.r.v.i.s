# Panduan Memahami PROBSTAT LAB

## A. Gambaran besar

- **HTML** = kerangka (apa saja yang ada di halaman). File: `templates/index.html`
- **CSS** = tampilan (warna, letak, ukuran). File: `static/css/style.css`
- **JavaScript** = perilaku (apa yang terjadi saat diklik). Folder: `static/js/`
- **Flask (Python)** = dapur: memeriksa input dan menghitung.

Alur data:

```
Isi form → JavaScript mengumpulkan nilai → fetch() ke /api/... →
Flask memvalidasi → SciPy menghitung → jawaban JSON → JavaScript menampilkan
```

Aplikasi ini **satu halaman HTML** berisi 8 `<section class="view">`. Hanya satu yang terlihat. Menu mengubah alamat menjadi `#kalkulator`, `#simulasi`, dst.

```js
// main.js - showView()
const name = location.hash.slice(1) || "dashboard";      // ambil nama halaman
v.classList.toggle("is-active", v === view);             // tampilkan yang dipilih saja
```

```css
.view { display: none; }            /* semua disembunyikan */
.view.is-active { display: block; } /* kecuali yang aktif */
```

| File JS | Tugas |
|---|---|
| `main.js` | data bersama, `api()`, navigasi, form dinamis, halaman Diskrit/Kontinu dan Panduan |
| `charts.js` | semua grafik |
| `calculator.js` | halaman kalkulator |
| `simulation.js` | simulasi dan animasi |
| `ai.js` | halaman AI, lalu fungsi `start()` yang menyalakan aplikasi |

Urutan `<script>` di HTML penting: `main.js` dulu karena file lain memakai fungsinya.

### Tiga hal yang perlu kamu kuasai

1. **Mengambil elemen:** `$("#resValue")` sama dengan `document.querySelector`.
2. **Mendengar kejadian:** `form.addEventListener("submit", ...)`.
3. **Meminta data:** `await api("/api/calculate", request)`. Di dalamnya ada `fetch`. `await` artinya "tunggu jawaban server".

Variabel CSS: warna ditulis sekali di `:root` (misalnya `--teal`) lalu dipakai dengan `var(--teal)`.

---

## B. Penjelasan tiap halaman

### 1. Dashboard
- **HTML:** `#view-dashboard`: blok `.hero` (judul + grafik), dua daftar `<ol class="specimen">`, dan `<ol class="pipeline">`.
- **CSS:** `.hero` memakai `display: grid; grid-template-columns: 2fr 3fr` (grafik lebih lebar). Nomor 01, 02 dibuat CSS dengan `counter`.
- **JS:** `renderDashboard()` mengisi daftar dari data server. `start()` menggambar kurva normal.
- **Backend:** `/api/meta` (daftar distribusi), `/api/calculate` (kurva).

### 2 & 3. Distribusi Diskrit dan Kontinu
- **HTML:** `.catalog` berisi daftar tombol (kiri) dan `.datasheet` (kanan).
- **CSS:** grid 2 kolom `210px 1fr`. Tombol terpilih ditandai `[aria-pressed="true"]`.
- **JS:** `Catalog.render(kind)` di `main.js`.
- **Backend:** materi dari `guide.py`, grafik dari `/api/calculate`.

```js
el("button", { onclick: () => this.select(d.id) }, d.name)  // buat tombol + aksinya
```

### 4. Kalkulator
- **HTML:** `.workbench`: form `#calcForm` (kiri) dan `#calcResult` (kanan).
- **CSS:** `.params { position: sticky }` membuat form tetap terlihat saat digulir.
- **JS:** `createForm("calc")` membuat input sesuai distribusi. `Calculator.run()` mengirim, `render()` menampilkan.
- **Backend:** `app.py → api_calculate → calculator.calculate()`.

```js
paramBox.replaceChildren(...dist.params.map((p) => field(prefix, p.name, p.label, p.default)));
// baca: untuk setiap parameter distribusi, buat satu kotak input
```

### 5. Simulasi
- **HTML:** `.control-bar` (kendali), `.meter` (angka berjalan), grafik, tabel.
- **CSS:** `flex-wrap: wrap` agar kendali turun baris di layar kecil.
- **JS:** `Simulation.run()` meminta sampel; `play()` memutar 60 "bingkai".
- **Backend:** `simulation.simulate()`.

```js
this.timer = setInterval(step, 100);  // jalankan step() tiap 0,1 detik
```
Animasinya bukan angka buatan: server mengambil sampel acak lalu mencatat keadaan setelah 1, ..., N percobaan.

### 6. AI Assistant
- **HTML:** `.console`: bilah konteks, tombol `.chips`, riwayat `#aiLog`, form pertanyaan.
- **CSS:** `.chips button { border-radius: 99px }` membuat tombol bulat.
- **JS:** `Assistant.send()`; `renderText()` menampilkan jawaban dengan aman (tanpa `innerHTML`).
- **Backend:** `ai_service.ask()`.

### 7. Panduan
- **HTML:** `.reader`: daftar isi `.toc` dan isi `.lesson`.
- **CSS:** lebar isi dibatasi 720px agar enak dibaca.
- **JS:** `Guide.render()`. Penyelesaian contoh soal diminta ke kalkulator.
- **Backend:** `guide.py`.

### 8. Tentang
Hanya HTML dan CSS (`<dl>` = daftar istilah dan keterangannya). Tanpa JavaScript khusus.

---

## C. Dokumentasi fitur

### Kalkulator
- **Fungsi:** menghitung peluang dan menampilkan langkahnya.
- **Cara kerja:** validasi → buat objek distribusi SciPy → `pmf`, `cdf`, atau `sf`.
- **Rumus:** lihat `INFO["formula"]` di tiap file `backend/distributions/`.
- **File:** `calculator.js`, `calculator.py`, `common.py`, `distributions/`.
- **Contoh:** Binomial n=6, p=0,25, k=2 → 0.29663086 (29,6631%).

| Distribusi | Fungsi SciPy | Mean | Varians |
|---|---|---|---|
| Binomial | `binom(n, p)` | np | np(1−p) |
| Geometrik | `geom(p)` | 1/p | (1−p)/p² |
| Hipergeometrik | `hypergeom(N, K, n)` | nK/N | n(K/N)(1−K/N)(N−n)/(N−1) |
| Poisson | `poisson(λ)` | λ | λ |
| Normal | `norm(μ, σ)` | μ | σ² |
| Uniform | `uniform(a, b−a)` | (a+b)/2 | (b−a)²/12 |
| Gamma | `gamma(α, scale=θ)` | αθ | αθ² |
| Beta | `beta(α, β)` | α/(α+β) | αβ/((α+β)²(α+β+1)) |

### Grafik
- **Fungsi:** memperlihatkan PMF/PDF dan CDF; bagian yang ditanyakan diwarnai.
- **Alur:** server mengirim titik x dan y → `Charts.distribution()` → Plotly.
- **Contoh:** Normal 3900–4600 → area di bawah kurva diarsir.
- **File:** `charts.js`, fungsi `_discrete_chart` / `_continuous_chart`.

### Simulasi
- **Fungsi:** membuktikan teori dengan percobaan acak.
- **Cara kerja:** `dist.rvs()` membuat sampel; frekuensi relatif = frekuensi / N.
- **Seed:** angka awal pengacak. Seed sama menghasilkan sampel sama.
- **Contoh:** 1000 percobaan → peluang empiris dekat, tapi tidak persis, dengan teori.
- **File:** `simulation.js`, `simulation.py`.

### AI
- **Fungsi:** menjelaskan, merangkum, dan membuat soal studi kasus.
- **Alur:** browser mengirim input hitungan → server **menghitung ulang** → hasil asli dikirim ke Gemini.
- **Contoh:** klik "Buat soal studi kasus" setelah menghitung binomial → soal dengan n=6 dan p=0,25.
- **File:** `ai.js`, `ai_service.py`.

---

## D. Kemungkinan pertanyaan dosen

**Apa beda PMF dan PDF?**
PMF memberi peluang di satu titik (diskrit). PDF memberi kepadatan; peluang kontinu adalah luas di bawah kurva, jadi P(X = x) = 0.

**Mengapa nilai PDF boleh lebih dari 1?**
Karena itu kepadatan, bukan peluang. Contoh: uniform pada [0; 0,5] punya f(x) = 2.

**Apa itu CDF?**
F(x) = P(X ≤ x), peluang kumulatif.

**Mengapa P(X ≥ k) memakai `sf(k−1)`?**
`sf(x)` artinya P(X > x). Untuk bilangan bulat, P(X ≥ k) = P(X > k−1).

**Beda binomial dan hipergeometrik?**
Binomial: peluang tetap, percobaan bebas. Hipergeometrik: tanpa pengembalian, peluang berubah.

**Mengapa hitungan tidak dikerjakan AI?**
AI bisa salah menghitung. SciPy memberi hasil yang bisa diverifikasi; AI hanya menjelaskan.

**Di mana API key disimpan?**
Di environment variable di server, tidak pernah dikirim ke browser.

**Mengapa validasi ada di backend?**
Pengecekan di browser bisa dilewati, sehingga server tetap harus memeriksa.

**Mengapa hasil simulasi tidak sama persis dengan teori?**
Sampelnya acak. Makin banyak percobaan, selisihnya cenderung mengecil (hukum bilangan besar).

**Mengapa tanpa React atau Bootstrap?**
Aplikasinya kecil, dan kode HTML/CSS/JS biasa lebih mudah dipahami dan dijelaskan.

Catatan: validasi input di proyek ini dilakukan di backend; browser menampilkan pesan error dari server.

---

## E. Latihan supaya benar-benar paham

1. Ubah `--teal` di `style.css`, lihat apa saja yang berubah.
2. Ubah kecepatan animasi (angka `100` di `simulation.js`).
3. Tambah satu `<dt>`/`<dd>` di halaman Tentang.
4. Ubah nilai bawaan `n` di `binomial.py`, lalu muat ulang halaman.
5. Buka DevTools (F12) → Network, tekan **Hitung**, lihat data yang dikirim dan diterima.
