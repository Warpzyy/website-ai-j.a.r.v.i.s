"""Pengujian otomatis. Jalankan:  python -m pytest -q"""
import math

import pytest

from app import app
from backend.distributions import MODULES


@pytest.fixture
def client(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    return app.test_client()


def req(distribution, params, mode, query):
    return {"distribution": distribution, "params": params, "mode": mode, "query": query}


def comb_pmf(n, p, k):
    return math.comb(n, k) * p**k * (1 - p) ** (n - k)


# (permintaan, jawaban yang dihitung manual / dari modul)
CASES = [
    (req("binomial", {"n": 6, "p": 0.25}, "eq", {"k": 0}), 0.75**6),
    (req("binomial", {"n": 6, "p": 0.25}, "eq", {"k": 2}), comb_pmf(6, 0.25, 2)),
    (req("binomial", {"n": 6, "p": "0,25"}, "le", {"k": 3}), sum(comb_pmf(6, 0.25, i) for i in range(4))),
    (req("binomial", {"n": 6, "p": 0.25}, "ge", {"k": 4}), sum(comb_pmf(6, 0.25, i) for i in range(4, 7))),
    (req("geometric", {"p": 0.2}, "eq", {"k": 3}), 0.8**2 * 0.2),
    (req("geometric", {"p": 0.2}, "le", {"k": 3}), 1 - 0.8**3),
    (req("hypergeometric", {"N": 20, "K": 8, "n": 5}, "eq", {"k": 3}), 56 * 66 / 15504),
    (req("poisson", {"lam": 5}, "eq", {"k": 2}), math.exp(-5) * 25 / 2),
    (req("poisson", {"lam": 5}, "ge", {"k": 2}), 1 - math.exp(-5) * 6),
    (req("normal", {"mu": 0, "sigma": 1}, "between", {"x1": -1, "x2": 1}), math.erf(1 / math.sqrt(2))),
    (req("normal", {"mu": 4200, "sigma": 225}, "ge", {"x": 4200}), 0.5),
    (req("uniform", {"a": 70, "b": 90}, "between", {"x1": 75, "x2": 85}), 0.5),
    (req("uniform", {"a": 70, "b": 90}, "ge", {"x": 80}), 0.5),
    (req("gamma", {"alpha": 2, "theta": 3}, "le", {"x": 6}), 1 - 3 * math.exp(-2)),
    # Beta(2,5): F(x) = 1 − (1−x)^6 − 6x(1−x)^5
    (req("beta", {"alpha": 2, "beta": 5}, "le", {"x": 0.4}), 1 - 0.6**6 - 6 * 0.4 * 0.6**5),
]


@pytest.mark.parametrize("request_data, expected", CASES)
def test_probability(client, request_data, expected):
    response = client.post("/api/calculate", json=request_data)
    assert response.status_code == 200, response.json
    assert response.json["probability"] == pytest.approx(expected, abs=1e-9)
    assert response.json["steps"] and response.json["chart"]["x"]


INVALID = [
    req("binomial", {"n": 0, "p": 0.5}, "eq", {"k": 0}),
    req("binomial", {"n": 5, "p": 1.2}, "eq", {"k": 0}),
    req("binomial", {"n": 5, "p": 0.5}, "eq", {"k": 6}),
    req("binomial", {"n": 2.5, "p": 0.5}, "eq", {"k": 1}),
    req("binomial", {"n": "", "p": 0.5}, "eq", {"k": 1}),
    req("binomial", {"n": "nan", "p": 0.5}, "eq", {"k": 1}),
    req("geometric", {"p": 0}, "eq", {"k": 1}),
    req("geometric", {"p": 0.5}, "eq", {"k": 0}),
    req("hypergeometric", {"N": 10, "K": 11, "n": 2}, "eq", {"k": 1}),
    req("hypergeometric", {"N": 10, "K": 5, "n": 11}, "eq", {"k": 1}),
    req("poisson", {"lam": -1}, "eq", {"k": 1}),
    req("normal", {"mu": 0, "sigma": 0}, "le", {"x": 1}),
    req("normal", {"mu": 0, "sigma": 1}, "between", {"x1": 2, "x2": 1}),
    req("uniform", {"a": 5, "b": 5}, "le", {"x": 1}),
    req("gamma", {"alpha": -1, "theta": 1}, "le", {"x": 1}),
    req("beta", {"alpha": 2, "beta": 2}, "le", {"x": 1.5}),
    req("tidak-ada", {}, "eq", {}),
]


@pytest.mark.parametrize("request_data", INVALID)
def test_invalid_input(client, request_data):
    response = client.post("/api/calculate", json=request_data)
    assert response.status_code == 400
    assert response.json["error"]


@pytest.mark.parametrize("module", MODULES, ids=lambda m: m.INFO["id"])
def test_simulation_close_to_theory(client, module):
    from backend.guide import GUIDE

    data = {**GUIDE[module.INFO["id"]]["example"]["request"], "trials": 50000, "seed": 7}
    response = client.post("/api/simulate", json=data)
    assert response.status_code == 200, response.json
    result = response.json
    assert result["empirical_event"] == pytest.approx(result["theory_event"], abs=0.01)
    assert sum(row["frequency"] for row in result["table"]) == 50000
    assert result["frames"][-1]["n"] == 50000


def test_extreme_shapes_still_return_valid_json(client):
    for data in [
        req("beta", {"alpha": 0.5, "beta": 0.5}, "le", {"x": 0}),
        req("gamma", {"alpha": 0.5, "theta": 1}, "le", {"x": 0}),
        req("binomial", {"n": 1000, "p": 0.5}, "le", {"k": 500}),
        req("poisson", {"lam": 1000}, "eq", {"k": 1000}),
    ]:
        response = client.post("/api/calculate", json=data)
        assert response.status_code == 200
        assert "Infinity" not in response.get_data(as_text=True)


def test_ai_without_key_is_clear(client):
    calculation = req("binomial", {"n": 6, "p": 0.25}, "eq", {"k": 2})
    response = client.post("/api/ai", json={"task": "case", "calculation": calculation})
    assert response.status_code == 503
    assert "API key" in response.json["error"]


def test_pages(client):
    assert client.get("/").status_code == 200
    assert len(client.get("/api/meta").json["distributions"]) == 8
