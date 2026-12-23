"""Daftar delapan distribusi. Menambah distribusi baru cukup didaftarkan di sini."""
from ..common import ValidationError
from . import beta, binomial, gamma, geometric, hypergeometric, normal, poisson, uniform

MODULES = [binomial, geometric, hypergeometric, poisson, normal, uniform, gamma, beta]
REGISTRY = {module.INFO["id"]: module for module in MODULES}


def get_module(dist_id):
    if not isinstance(dist_id, str) or dist_id not in REGISTRY:
        raise ValidationError("Distribusi tidak dikenal.")
    return REGISTRY[dist_id]
