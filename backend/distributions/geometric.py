"""Distribusi Geometrik (scipy.stats.geom).

X = nomor percobaan saat sukses PERTAMA terjadi, jadi k mulai dari 1.
"""
from scipy import stats

from ..common import fmt, get_number, param

INFO = {
    "id": "geometric",
    "name": "Geometrik",
    "kind": "diskrit",
    "summary": "Nomor percobaan saat sukses pertama muncul.",
    "formula": "P(X = k) = (1−p)^(k−1) · p",
    "params": [param("p", "Peluang sukses (p)", 0.2, hint="0,001 sampai 1")],
    "k_default": 3,
}


def validate(data):
    return {"p": get_number(data, "p", "p", low=0.001, high=1)}


def k_range(params):
    return 1, 100000


def frozen(params):
    return stats.geom(params["p"])


def point_formula(params, k):
    p = params["p"]
    q = 1 - p
    substitution = f"P(X = {k}) = {fmt(q)}^({k} − 1) · {fmt(p)}"
    steps = [
        f"Peluang gagal: q = 1 − p = {fmt(q)}",
        f"Sebelum sukses ada {k - 1} kegagalan: {fmt(q)}^{k - 1} = {fmt(q ** (k - 1))}",
        f"Kalikan dengan peluang sukses: {fmt(q ** (k - 1))} · {fmt(p)} = {fmt(frozen(params).pmf(k))}",
    ]
    return substitution, steps


def mode(params):
    return "1"
