"""Distribusi Beta pada selang 0 sampai 1 (scipy.stats.beta)."""
from scipy import special, stats

from ..common import fmt, get_number, param

INFO = {
    "id": "beta",
    "name": "Beta",
    "kind": "kontinu",
    "summary": "Nilai berupa proporsi antara 0 dan 1.",
    "formula": "f(x) = x^(α−1) · (1−x)^(β−1) / B(α,β), 0 ≤ x ≤ 1",
    "params": [
        param("alpha", "Shape pertama (α)", 2, hint="0,05 - 1000"),
        param("beta", "Shape kedua (β)", 5, hint="0,05 - 1000"),
    ],
    "x_default": {"x": 0.4, "x1": 0.2, "x2": 0.5},
}


def validate(data):
    return {
        "alpha": get_number(data, "alpha", "α", low=0.05, high=1000),
        "beta": get_number(data, "beta", "β", low=0.05, high=1000),
    }


def x_domain(params):
    return 0, 1


def frozen(params):
    return stats.beta(params["alpha"], params["beta"])


def density_text(params, x):
    a, b = params["alpha"], params["beta"]
    return f"f({fmt(x)}) = {fmt(x)}^({fmt(a)}−1) · (1−{fmt(x)})^({fmt(b)}−1) / B({fmt(a)},{fmt(b)})"


def cdf_steps(params, x):
    a, b = params["alpha"], params["beta"]
    return [
        f"Fungsi beta: B({fmt(a)},{fmt(b)}) = Γ(α)·Γ(β)/Γ(α+β) = {fmt(special.beta(a, b))}",
        f"F({fmt(x)}) = fungsi beta tak lengkap teregularisasi I_x(α,β) = {fmt(special.betainc(a, b, x))}",
    ]


def mode(params):
    a, b = params["alpha"], params["beta"]
    if a > 1 and b > 1:
        return fmt((a - 1) / (a + b - 2))
    return "tidak tunggal (α atau β ≤ 1)"
