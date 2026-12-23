"""Distribusi Poisson (scipy.stats.poisson)."""
import math

from scipy import stats

from ..common import fmt, get_number, param

INFO = {
    "id": "poisson",
    "name": "Poisson",
    "kind": "diskrit",
    "summary": "Banyaknya kejadian dalam satu selang waktu atau area.",
    "formula": "P(X = k) = e^(−λ) · λ^k / k!",
    "params": [param("lam", "Rata-rata kejadian (λ)", 5, hint="lebih dari 0, maks 1000")],
    "k_default": 2,
}


def validate(data):
    return {"lam": get_number(data, "lam", "λ", low=0, high=1000, low_open=True)}


def k_range(params):
    return 0, 100000


def frozen(params):
    return stats.poisson(params["lam"])


def point_formula(params, k):
    lam = params["lam"]
    substitution = f"P(X = {k}) = e^(−{fmt(lam)}) · {fmt(lam)}^{k} / {k}!"
    steps = [f"Hitung e^(−λ): e^(−{fmt(lam)}) = {fmt(math.exp(-lam))}"]
    if k <= 20 and lam <= 100:
        steps += [
            f"Hitung λ^k: {fmt(lam)}^{k} = {fmt(lam ** k)}",
            f"Hitung faktorial: {k}! = {math.factorial(k)}",
        ]
    else:
        steps.append("Angka λ^k dan k! sangat besar, jadi dihitung lewat logaritma agar tidak overflow.")
    steps.append(f"Gabungkan: P(X = {k}) = {fmt(frozen(params).pmf(k))}")
    return substitution, steps


def mode(params):
    lam = params["lam"]
    if lam >= 1 and lam == int(lam):
        return f"{int(lam) - 1} dan {int(lam)}"
    return str(math.floor(lam))
