"""Distribusi Binomial (scipy.stats.binom)."""
import math

from scipy import stats

from ..common import fmt, get_number, param

INFO = {
    "id": "binomial",
    "name": "Binomial",
    "kind": "diskrit",
    "summary": "Banyaknya sukses dari n percobaan yang saling bebas.",
    "formula": "P(X = k) = C(n,k) · p^k · (1−p)^(n−k)",
    "params": [
        param("n", "Jumlah percobaan (n)", 6, "1", "bilangan bulat 1 - 1000"),
        param("p", "Peluang sukses (p)", 0.25, hint="antara 0 dan 1"),
    ],
    "k_default": 2,
}


def validate(data):
    return {
        "n": get_number(data, "n", "n", integer=True, low=1, high=1000),
        "p": get_number(data, "p", "p", low=0, high=1),
    }


def k_range(params):
    return 0, params["n"]


def frozen(params):
    return stats.binom(params["n"], params["p"])


def point_formula(params, k):
    """Kembalikan (substitusi, langkah-langkah) untuk P(X = k)."""
    n, p = params["n"], params["p"]
    q = 1 - p
    substitution = f"P(X = {k}) = C({n},{k}) · {fmt(p)}^{k} · {fmt(q)}^{n - k}"
    comb = math.comb(n, k)
    comb_text = str(comb) if comb < 10**15 else f"{float(comb):.6e}"
    steps = [
        f"Peluang gagal: q = 1 − p = 1 − {fmt(p)} = {fmt(q)}",
        f"Kombinasi: C({n},{k}) = {n}! / ({k}! · {n - k}!) = {comb_text}",
        f"Pangkat sukses: {fmt(p)}^{k} = {fmt(p ** k)}",
        f"Pangkat gagal: {fmt(q)}^{n - k} = {fmt(q ** (n - k))}",
        f"Kalikan ketiganya: P(X = {k}) = {fmt(frozen(params).pmf(k))}",
    ]
    return substitution, steps


def mode(params):
    n, p = params["n"], params["p"]
    m = (n + 1) * p
    if 0 < p < 1 and abs(m - round(m)) < 1e-9:
        return f"{round(m) - 1} dan {round(m)}"
    return str(min(n, math.floor(m)))
