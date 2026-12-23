"""Distribusi Uniform kontinu (scipy.stats.uniform)."""
from scipy import stats

from ..common import ValidationError, fmt, get_number, param

INFO = {
    "id": "uniform",
    "name": "Uniform",
    "kind": "kontinu",
    "summary": "Semua nilai dalam selang [a, b] sama mungkinnya.",
    "formula": "f(x) = 1/(b−a), untuk a ≤ x ≤ b",
    "params": [param("a", "Batas bawah (a)", 70), param("b", "Batas atas (b)", 90, hint="lebih besar dari a")],
    "x_default": {"x": 85, "x1": 75, "x2": 85},
}


def validate(data):
    a = get_number(data, "a", "a", low=-1e9, high=1e9)
    b = get_number(data, "b", "b", low=-1e9, high=1e9)
    if b <= a:
        raise ValidationError("Batas atas (b) harus lebih besar daripada batas bawah (a).")
    if b - a < 1e-6:
        raise ValidationError("Selang [a, b] terlalu sempit.")
    return {"a": a, "b": b}


def x_domain(params):
    return None, None


def frozen(params):
    # SciPy memakai loc = a dan scale = lebar selang (b − a)
    return stats.uniform(loc=params["a"], scale=params["b"] - params["a"])


def density_text(params, x):
    a, b = params["a"], params["b"]
    if a <= x <= b:
        return f"f({fmt(x)}) = 1/({fmt(b)} − {fmt(a)})"
    return f"f({fmt(x)}) = 0 karena x di luar selang"


def cdf_steps(params, x):
    a, b = params["a"], params["b"]
    if x <= a:
        return [f"x = {fmt(x)} berada di kiri a = {fmt(a)}, jadi F({fmt(x)}) = 0"]
    if x >= b:
        return [f"x = {fmt(x)} berada di kanan b = {fmt(b)}, jadi F({fmt(x)}) = 1"]
    return [f"F({fmt(x)}) = (x − a)/(b − a) = ({fmt(x)} − {fmt(a)}) / ({fmt(b)} − {fmt(a)}) = {fmt((x - a) / (b - a))}"]


def mode(params):
    return "semua nilai di [a, b]"
