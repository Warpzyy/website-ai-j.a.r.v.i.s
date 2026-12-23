"""Materi Panduan Pembelajaran.

Penyelesaian contoh soal TIDAK ditulis manual: frontend mengirim "request"
ke kalkulator, jadi angkanya selalu sama dengan hasil hitungan SciPy.
"""

MODULE = "Modul kuliah Pertemuan 12 - Distribusi Probabilitas"


def _extra(title, url):
    return {"text": f"Referensi tambahan (bukan dari modul kuliah): {title}", "url": url}


def _module():
    return {"text": MODULE, "url": None}


def _example(question, distribution, params, mode, query):
    return {
        "question": question,
        "request": {"distribution": distribution, "params": params, "mode": mode, "query": query},
    }


GUIDE = {
    "binomial": {
        "definition": "Peluang banyaknya sukses dari sejumlah percobaan yang sama, tiap percobaan hanya punya dua hasil.",
        "traits": ["Jumlah percobaan n tetap", "Hasil hanya sukses atau gagal", "p tetap di setiap percobaan", "Antar percobaan saling bebas"],
        "use": "Menghitung peluang k kejadian dari n kesempatan.",
        "symbols": ["n = jumlah percobaan", "k = jumlah sukses", "p = peluang sukses", "C(n,k) = kombinasi"],
        "example": _example("Ada 6 penerbangan Yogyakarta–Medan per hari, 25% terlambat. Berapa peluang tepat 2 penerbangan terlambat?",
                            "binomial", {"n": 6, "p": 0.25}, "eq", {"k": 2}),
        "daily": "Jumlah barang cacat dari satu kotak, jumlah soal tebakan yang benar.",
        "source": _module(),
    },
    "geometric": {
        "definition": "Peluang sukses pertama terjadi tepat pada percobaan ke-k.",
        "traits": ["Percobaan diulang sampai sukses pertama", "Peluang p tetap", "Antar percobaan saling bebas", "Tanpa ingatan (memoryless)"],
        "use": "Memperkirakan berapa kali harus mencoba sampai berhasil.",
        "symbols": ["p = peluang sukses", "k = nomor percobaan sukses pertama (1, 2, 3, ...)"],
        "example": _example("Peluang sebuah panggilan dijawab adalah 0,2. Berapa peluang baru dijawab pada panggilan ke-3?",
                            "geometric", {"p": 0.2}, "eq", {"k": 3}),
        "daily": "Jumlah lemparan sampai dapat angka 6, jumlah percobaan login sampai berhasil.",
        "source": _extra("OpenStax, Introductory Statistics 2e, bagian 4.4",
                         "https://openstax.org/books/introductory-statistics-2e/pages/4-4-geometric-distribution"),
    },
    "hypergeometric": {
        "definition": "Peluang k sukses pada sampel yang diambil dari populasi terbatas tanpa pengembalian.",
        "traits": ["Populasi terbatas", "Dua hasil: sukses atau gagal", "Antar pengambilan saling bergantung", "Peluang berubah tiap pengambilan"],
        "use": "Pemeriksaan sampel dan pemilihan anggota dari kelompok.",
        "symbols": ["N = populasi", "K = sukses di populasi (di modul ditulis S)", "n = ukuran sampel", "k = sukses di sampel (di modul ditulis x)"],
        "example": _example("Dari 20 karyawan, 8 pernah training. Dipilih 5 orang. Berapa peluang tepat 3 di antaranya pernah training?",
                            "hypergeometric", {"N": 20, "K": 8, "n": 5}, "eq", {"k": 3}),
        "daily": "Mengambil kartu dari satu dek, memeriksa sampel produk dari satu kardus.",
        "source": _module(),
    },
    "poisson": {
        "definition": "Peluang banyaknya kejadian dalam selang waktu, jarak, atau area tertentu.",
        "traits": ["Kejadian dihitung dalam satu selang", "Antar selang saling bebas", "Peluang sebanding dengan panjang selang", "Rata-rata = varians = λ"],
        "use": "Menghitung antrean, kedatangan, dan kejadian per satuan waktu.",
        "symbols": ["λ = rata-rata kejadian (di modul ditulis μ)", "k = jumlah kejadian", "e ≈ 2,718"],
        "example": _example("Rata-rata 5 nasabah per jam melapor soal kartu ATM. Berapa peluang tepat 2 nasabah datang?",
                            "poisson", {"lam": 5}, "eq", {"k": 2}),
        "daily": "Jumlah pesan masuk per jam, jumlah salah ketik per halaman.",
        "source": _module(),
    },
    "normal": {
        "definition": "Distribusi kontinu berbentuk lonceng yang simetris di rata-rata.",
        "traits": ["Mean = median = modus", "Simetris", "Luas total kurva 1", "Sekitar 68% data dalam μ ± σ dan 95% dalam μ ± 2σ"],
        "use": "Memodelkan data yang mengumpul di sekitar rata-rata.",
        "symbols": ["μ = rata-rata", "σ = standar deviasi", "Z = (x − μ)/σ"],
        "example": _example("Harga saham rata-rata Rp4.200 dengan standar deviasi Rp225. Berapa peluang harga antara Rp3.900 dan Rp4.600?",
                            "normal", {"mu": 4200, "sigma": 225}, "between", {"x1": 3900, "x2": 4600}),
        "daily": "Tinggi badan, nilai ujian kelas besar, galat pengukuran.",
        "source": _module(),
    },
    "uniform": {
        "definition": "Distribusi kontinu dengan kepadatan yang sama di seluruh selang [a, b].",
        "traits": ["Kurva berbentuk persegi panjang", "Kepadatan 1/(b−a)", "Selang sama panjang punya peluang sama"],
        "use": "Saat hanya diketahui batas bawah dan batas atas.",
        "symbols": ["a = batas bawah", "b = batas atas"],
        "example": _example("Lama terbang Surabaya–Jakarta antara 70–90 menit (uniform). Berapa peluang antara 75 dan 85 menit?",
                            "uniform", {"a": 70, "b": 90}, "between", {"x1": 75, "x2": 85}),
        "daily": "Waktu tunggu bus yang datang tiap 10 menit, angka acak dari komputer.",
        "source": _module(),
    },
    "gamma": {
        "definition": "Distribusi kontinu untuk nilai positif, sering dipakai untuk lama menunggu.",
        "traits": ["Hanya bernilai ≥ 0", "Miring ke kanan", "α mengatur bentuk, θ mengatur skala", "α = 1 menjadi distribusi eksponensial"],
        "use": "Waktu tunggu sampai beberapa kejadian, total durasi layanan.",
        "symbols": ["α = shape", "θ = scale", "Γ = fungsi gamma"],
        "example": _example("Waktu layanan berdistribusi Gamma dengan α = 2 dan θ = 3 menit. Berapa peluang selesai dalam 6 menit?",
                            "gamma", {"alpha": 2, "theta": 3}, "le", {"x": 6}),
        "daily": "Lama sampai pelanggan ke-2 datang, curah hujan.",
        "source": _extra("NIST/SEMATECH e-Handbook of Statistical Methods, Gamma Distribution",
                         "https://itl.nist.gov/div898/handbook/eda/section3/eda366b.htm"),
    },
    "beta": {
        "definition": "Distribusi kontinu pada selang 0 sampai 1, cocok untuk proporsi.",
        "traits": ["Domain 0 sampai 1", "Bentuknya lentur", "α = β berarti simetris", "α = β = 1 menjadi uniform(0,1)"],
        "use": "Memodelkan persentase atau peluang yang belum pasti.",
        "symbols": ["α, β = parameter bentuk", "B(α,β) = fungsi beta"],
        "example": _example("Proporsi tugas selesai tepat waktu berdistribusi Beta(2, 5). Berapa peluang proporsinya paling banyak 0,4?",
                            "beta", {"alpha": 2, "beta": 5}, "le", {"x": 0.4}),
        "daily": "Tingkat keberhasilan, persentase waktu server sibuk.",
        "source": _extra("NIST/SEMATECH e-Handbook of Statistical Methods, Beta Distribution",
                         "https://itl.nist.gov/div898/handbook/eda/section3/eda366h.htm"),
    },
}
