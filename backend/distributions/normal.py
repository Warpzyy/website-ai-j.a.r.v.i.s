"""Distribusi Normal (scipy.stats.norm)."""
import math

from scipy import stats

from ..common import fmt, get_number, param

INFO = {
    "id": "normal",
    "name": "Normal",
    "kind": "kontinu",
    "summary": "Kurva lonceng simetris di sekitar rata-rata.",
    "formula": "f(x) = 1/(σ√(2π)) · e^(−(x−μ)² / (2σ²))",
    "params": [
        param("mu", "Rata-rata (μ)", 4200),
        param("sigma", "Standar deviasi (σ)", 225, hint="harus positif"),
    ],
    "x_default": {"x": 4500, "x1": 3900, "x2": 4600},
}


def validate(data):
    return {
        "mu": get_number(data, "mu", "μ", low=-1e9, high=1e9),
        "sigma": get_number(data, "sigma", "σ", low=1e-6, high=1e9),
    }


def x_domain(params):
    return None, None


def frozen(params):
    return stats.norm(loc=params["mu"], scale=params["sigma"])


def density_text(params, x):
    mu, sigma = params["mu"], params["sigma"]
    return f"f({fmt(x)}) = 1/({fmt(sigma)}·√(2π)) · e^(−({fmt(x)}−{fmt(mu)})² / (2·{fmt(sigma)}²))"


def cdf_steps(params, x):
    """Langkah menghitung F(x) = P(X ≤ x) lewat skor Z."""
    mu, sigma = params["mu"], params["sigma"]
    z = (x - mu) / sigma
    phi = stats.norm.cdf(z)
    return [
        f"Skor Z untuk x = {fmt(x)}: Z = (x − μ)/σ = ({fmt(x)} − {fmt(mu)}) / {fmt(sigma)} = {fmt(z, 4)}",
        f"Luas kiri kurva normal baku: Φ({fmt(z, 4)}) = {fmt(phi)}, jadi F({fmt(x)}) = {fmt(phi)}",
    ]


def mode(params):
    return fmt(params["mu"])


def y_hint(params):
    return 1 / (params["sigma"] * math.sqrt(2 * math.pi))
