"""Distribusi Hipergeometrik (scipy.stats.hypergeom)."""
import math

from scipy import stats

from ..common import ValidationError, fmt, get_number, param

INFO = {
    "id": "hypergeometric",
    "name": "Hipergeometrik",
    "kind": "diskrit",
    "summary": "Sukses pada sampel yang diambil tanpa pengembalian.",
    "formula": "P(X = k) = C(K,k) · C(N−K, n−k) / C(N,n)",
    "params": [
        param("N", "Ukuran populasi (N)", 20, "1", "1 - 10000"),
        param("K", "Objek sukses di populasi (K)", 8, "1", "0 sampai N"),
        param("n", "Ukuran sampel (n)", 5, "1", "1 sampai N"),
    ],
    "k_default": 3,
}


def validate(data):
    N = get_number(data, "N", "N", integer=True, low=1, high=10000)
    K = get_number(data, "K", "K", integer=True, low=0)
    n = get_number(data, "n", "n", integer=True, low=1)
    if K > N:
        raise ValidationError("K tidak boleh melebihi N.")
    if n > N:
        raise ValidationError("n tidak boleh melebihi N.")
    return {"N": N, "K": K, "n": n}


def k_range(params):
    N, K, n = params["N"], params["K"], params["n"]
    return max(0, n - (N - K)), min(n, K)


def frozen(params):
    # Urutan argumen SciPy: (populasi, jumlah sukses, ukuran sampel)
    return stats.hypergeom(params["N"], params["K"], params["n"])


def _text(value):
    return str(value) if value < 10**15 else f"{value:.6e}" if value < 10**300 else "(sangat besar)"


def point_formula(params, k):
    N, K, n = params["N"], params["K"], params["n"]
    substitution = f"P(X = {k}) = C({K},{k}) · C({N - K},{n - k}) / C({N},{n})"
    a, b, c = math.comb(K, k), math.comb(N - K, n - k), math.comb(N, n)
    steps = [
        f"Cara memilih {k} sukses dari {K}: C({K},{k}) = {_text(a)}",
        f"Cara memilih {n - k} gagal dari {N - K}: C({N - K},{n - k}) = {_text(b)}",
        f"Semua cara memilih {n} dari {N}: C({N},{n}) = {_text(c)}",
        f"Bagi: (C({K},{k}) · C({N - K},{n - k})) / C({N},{n}) = {fmt(frozen(params).pmf(k))}",
    ]
    return substitution, steps


def mode(params):
    N, K, n = params["N"], params["K"], params["n"]
    m = (n + 1) * (K + 1) / (N + 2)
    low, high = k_range(params)
    if abs(m - round(m)) < 1e-9 and low <= round(m) - 1 and round(m) <= high:
        return f"{round(m) - 1} dan {round(m)}"
    return str(max(low, min(high, math.floor(m))))
