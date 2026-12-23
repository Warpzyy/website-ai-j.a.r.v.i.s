"""Distribusi Gamma, parameterisasi shape (α) dan scale (θ) (scipy.stats.gamma)."""
from scipy import special, stats

from ..common import fmt, get_number, param

INFO = {
    "id": "gamma",
    "name": "Gamma",
    "kind": "kontinu",
    "summary": "Lama menunggu sampai beberapa kejadian terjadi.",
    "formula": "f(x) = x^(α−1) · e^(−x/θ) / (Γ(α) · θ^α), x ≥ 0",
    "params": [
        param("alpha", "Shape (α)", 2, hint="0,05 - 1000"),
        param("theta", "Scale (θ)", 3, hint="harus positif"),
    ],
    "x_default": {"x": 6, "x1": 3, "x2": 9},
}


def validate(data):
    return {
        "alpha": get_number(data, "alpha", "α", low=0.05, high=1000),
        "theta": get_number(data, "theta", "θ", low=1e-4, high=1e6),
    }


def x_domain(params):
    return 0, None


def frozen(params):
    return stats.gamma(a=params["alpha"], scale=params["theta"])


def density_text(params, x):
    a, t = params["alpha"], params["theta"]
    return f"f({fmt(x)}) = {fmt(x)}^({fmt(a)}−1) · e^(−{fmt(x)}/{fmt(t)}) / (Γ({fmt(a)}) · {fmt(t)}^{fmt(a)})"


def cdf_steps(params, x):
    a, t = params["alpha"], params["theta"]
    u = x / t
    value = special.gammainc(a, u)
    return [
        f"Skala ulang: u = x/θ = {fmt(x)}/{fmt(t)} = {fmt(u)}",
        f"F({fmt(x)}) = fungsi gamma tak lengkap teregularisasi P(α, u) = P({fmt(a)}, {fmt(u)}) = {fmt(value)}",
    ]


def mode(params):
    a, t = params["alpha"], params["theta"]
    return fmt((a - 1) * t) if a >= 1 else "0 (kepadatan memuncak di 0)"
