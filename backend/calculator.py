"""Mesin hitung: menyusun hasil, langkah penyelesaian, dan data grafik.

Semua angka berasal dari SciPy. AI tidak pernah dipakai untuk menghitung.
"""
import math

import numpy as np

from .common import ValidationError, fmt, get_number
from .distributions import get_module

DISCRETE_MODES = ("eq", "le", "ge")
CONTINUOUS_MODES = ("between", "le", "ge")


def read_request(data):
    """Validasi seluruh permintaan. Dipakai kalkulator, simulasi, dan AI."""
    if not isinstance(data, dict):
        raise ValidationError("Format permintaan tidak valid.")
    module = get_module(data.get("distribution"))
    params = module.validate(data.get("params") or {})
    discrete = module.INFO["kind"] == "diskrit"
    mode = data.get("mode") or ("eq" if discrete else "between")
    if mode not in (DISCRETE_MODES if discrete else CONTINUOUS_MODES):
        raise ValidationError("Jenis probabilitas tidak sesuai dengan distribusi.")
    query = data.get("query") or {}

    if discrete:
        low, high = module.k_range(params)
        values = {"k": get_number(query, "k", "k", integer=True, low=low, high=high)}
    else:
        low, high = module.x_domain(params)
        low = -1e9 if low is None else low
        high = 1e9 if high is None else high
        if mode == "between":
            x1 = get_number(query, "x1", "Batas bawah interval", low=low, high=high)
            x2 = get_number(query, "x2", "Batas atas interval", low=low, high=high)
            if x2 < x1:
                raise ValidationError("Batas atas interval tidak boleh lebih kecil dari batas bawah.")
            values = {"x1": x1, "x2": x2}
        else:
            values = {"x": get_number(query, "x", "x", low=low, high=high)}
    return module, params, mode, values


def probability_of(dist, discrete, mode, values):
    """Hitung probabilitas sesuai jenis pertanyaan."""
    if discrete:
        k = values["k"]
        if mode == "eq":
            result = dist.pmf(k)
        elif mode == "le":
            result = dist.cdf(k)
        else:
            result = dist.sf(k - 1)  # P(X ≥ k) = P(X > k−1)
    elif mode == "between":
        x1, x2 = values["x1"], values["x2"]
        # Pakai sisi ekor yang lebih teliti bila interval jauh di kanan
        if dist.cdf(x1) > 0.5:
            result = dist.sf(x1) - dist.sf(x2)
        else:
            result = dist.cdf(x2) - dist.cdf(x1)
    elif mode == "le":
        result = dist.cdf(values["x"])
    else:
        result = dist.sf(values["x"])
    return min(1.0, max(0.0, float(result)))


def event_label(discrete, mode, values):
    if discrete:
        sign = {"eq": "=", "le": "≤", "ge": "≥"}[mode]
        return f"P(X {sign} {values['k']})"
    if mode == "between":
        return f"P({fmt(values['x1'])} ≤ X ≤ {fmt(values['x2'])})"
    sign = "≤" if mode == "le" else "≥"
    return f"P(X {sign} {fmt(values['x'])})"


def _discrete_steps(module, params, mode, values, dist, result):
    k = values["k"]
    low, high = module.k_range(params)
    if mode == "eq":
        substitution, steps = module.point_formula(params, k)
        return module.INFO["formula"], substitution, steps

    if mode == "le":
        formula = f"P(X ≤ k) = Σ P(X = i), untuk i = {low} sampai k"
        first, last = low, k
    else:
        formula = "P(X ≥ k) = 1 − P(X ≤ k−1)"
        first, last = low, k - 1

    if last < first:
        return formula, "P(X ≥ k) = 1 − 0", [f"Tidak ada nilai di bawah {k}, jadi hasilnya 1."]

    indexes = list(range(first, last + 1))
    shown = indexes if len(indexes) <= 8 else indexes[:4] + indexes[-3:]
    steps = [f"Rumus satu titik: {module.INFO['formula']}"]
    for position, i in enumerate(shown):
        if len(indexes) > 8 and position == 4:
            steps.append(f"... ({len(indexes) - 7} suku lain dihitung dengan cara yang sama) ...")
        steps.append(f"P(X = {i}) = {fmt(dist.pmf(i))}")
    total = dist.cdf(last)
    steps.append(f"Jumlah semua suku: P(X ≤ {last}) = {fmt(total)}")

    if mode == "le":
        substitution = f"P(X ≤ {k}) = " + (
            " + ".join(f"P(X={i})" for i in indexes)
            if len(indexes) <= 5
            else f"P(X={first}) + P(X={first + 1}) + ... + P(X={last})"
        )
    else:
        substitution = f"P(X ≥ {k}) = 1 − P(X ≤ {last})"
        steps.append(f"Komplemen: 1 − {fmt(total)} = {fmt(result)}")
    return formula, substitution, steps


def _continuous_steps(module, params, mode, values, dist, result):
    density = module.INFO["formula"]
    steps = ["Peubah kontinu: peluang adalah LUAS di bawah kurva, bukan tinggi kurva."]
    if mode == "between":
        x1, x2 = values["x1"], values["x2"]
        formula = f"{density};  P(a ≤ X ≤ b) = F(b) − F(a)"
        substitution = f"{event_label(False, mode, values)} = F({fmt(x2)}) − F({fmt(x1)})"
        steps += module.cdf_steps(params, x2) + module.cdf_steps(params, x1)
        steps.append(f"Selisih: {fmt(dist.cdf(x2))} − {fmt(dist.cdf(x1))} = {fmt(result)}")
    else:
        x = values["x"]
        steps += module.cdf_steps(params, x)
        if mode == "le":
            formula = f"{density};  P(X ≤ x) = F(x)"
            substitution = f"P(X ≤ {fmt(x)}) = F({fmt(x)})"
        else:
            formula = f"{density};  P(X ≥ x) = 1 − F(x)"
            substitution = f"P(X ≥ {fmt(x)}) = 1 − F({fmt(x)})"
            steps.append(f"Komplemen: 1 − {fmt(dist.cdf(x))} = {fmt(result)}")
    return formula, substitution, steps


def _clean(array):
    """JSON tidak mengenal tak hingga / NaN, jadi diganti null."""
    return [float(v) if math.isfinite(v) else None for v in array]


def _discrete_chart(module, params, mode, values, dist):
    low, high = module.k_range(params)
    k = values["k"]
    start = int(max(low, min(dist.ppf(0.0001), k - 2)))
    end = int(min(high, max(dist.ppf(0.9999), k + 2)))
    xs = np.arange(start, end + 1)
    if len(xs) > 1500:  # jaga agar grafik tetap ringan
        xs = np.unique(np.append(np.linspace(start, end, 1500).astype(int), k))
    if mode == "eq":
        selected = xs == k
    elif mode == "le":
        selected = xs <= k
    else:
        selected = xs >= k
    return {
        "type": "discrete",
        "x": xs.tolist(),
        "pmf": _clean(dist.pmf(xs)),
        "cdf": _clean(dist.cdf(xs)),
        "selected": selected.tolist(),
    }


def _continuous_chart(module, params, mode, values, dist):
    low, high = float(dist.ppf(0.001)), float(dist.ppf(0.999))
    points = [values[key] for key in values]
    span = high - low
    # Sertakan nilai x pengguna selama tidak terlalu jauh dari pusat grafik
    for point in points:
        if low - 2 * span <= point <= high + 2 * span:
            low, high = min(low, point), max(high, point)
    domain_low, domain_high = module.x_domain(params)
    if module.INFO["id"] == "uniform":
        low, high = params["a"] - 0.2 * span, params["b"] + 0.2 * span
    if module.INFO["id"] == "beta":
        low, high = 0.0, 1.0
    if domain_low is not None:
        low = max(low, domain_low)
    xs = np.linspace(low, high, 401)
    extra = [p for p in points if low <= p <= high]
    xs = np.unique(np.concatenate([xs, extra]))
    pdf = dist.pdf(xs)

    if mode == "between":
        region = [values["x1"], values["x2"]]
    elif mode == "le":
        region = [low, values["x"]]
    else:
        region = [values["x"], high]
    return {"type": "continuous", "x": xs.tolist(), "pdf": _clean(pdf), "cdf": _clean(dist.cdf(xs)), "region": region}


def statistics_of(module, params, dist):
    mean, variance = dist.stats(moments="mv")
    mean, variance = float(mean), float(variance)
    return {
        "mean": fmt(mean),
        "variance": fmt(variance),
        "std": fmt(math.sqrt(variance)),
        "mode": module.mode(params),
    }


def _chance_word(p):
    if p < 0.05:
        return "sangat kecil"
    if p < 0.3:
        return "kecil"
    if p < 0.7:
        return "sedang"
    if p < 0.95:
        return "besar"
    return "sangat besar"


def calculate(data):
    module, params, mode, values = read_request(data)
    discrete = module.INFO["kind"] == "diskrit"
    dist = module.frozen(params)
    result = probability_of(dist, discrete, mode, values)
    label = event_label(discrete, mode, values)

    builder = _discrete_steps if discrete else _continuous_steps
    formula, substitution, steps = builder(module, params, mode, values, dist, result)
    stats = statistics_of(module, params, dist)
    percent = result * 100

    notes = []
    density = None
    if not discrete and "x" in values:
        height = float(dist.pdf(values["x"]))
        density = {"text": module.density_text(params, values["x"]), "value": fmt(height)}
        notes.append("f(x) adalah kepadatan (tinggi kurva), bukan peluang di satu titik. P(X = x) = 0.")

    percent_text = "kurang dari 0,0001" if 0 < percent < 0.0001 else fmt(percent, 4)
    interpretation = (
        f"Pada distribusi {module.INFO['name']} ini, peluang kejadian {label} adalah {percent_text}%. "
        f"Artinya, dari 100 kali pengulangan yang serupa, kejadian ini diharapkan muncul sekitar {fmt(percent, 2)} kali."
    )
    conclusion = (
        f"{label} = {fmt(result)} (peluang {_chance_word(result)}). "
        f"Rata-rata distribusi {stats['mean']} dengan standar deviasi {stats['std']}."
    )

    return {
        "distribution": module.INFO["id"],
        "name": module.INFO["name"],
        "kind": module.INFO["kind"],
        "params": params,
        "mode": mode,
        "query": values,
        "label": label,
        "probability": result,
        "probability_text": fmt(result, 8),
        "percent_text": percent_text,
        "formula": formula,
        "substitution": substitution,
        "steps": steps + [f"Jadi {label} = {fmt(result)} = {percent_text}%"],
        "density": density,
        "notes": notes,
        "stats": stats,
        "interpretation": interpretation,
        "conclusion": conclusion,
        "chart": (_discrete_chart if discrete else _continuous_chart)(module, params, mode, values, dist),
    }
