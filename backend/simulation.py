"""Simulasi Monte Carlo: ambil sampel acak lalu bandingkan dengan teori."""
import secrets

import numpy as np

from .calculator import event_label, probability_of, read_request
from .common import fmt, get_number

MAX_TRIALS = 100_000
FRAMES = 60  # banyaknya "bingkai" animasi di frontend


def _discrete_bins(dist, samples):
    """Kelompokkan nilai diskrit. Kalau nilainya terlalu banyak, pakai rentang."""
    low = int(min(samples.min(), dist.ppf(0.001)))
    high = int(max(samples.max(), dist.ppf(0.999)))
    width = max(1, int(np.ceil((high - low + 1) / 30)))
    bins = []
    for start in range(low, high + 1, width):
        end = start + width - 1
        label = str(start) if width == 1 else f"{start}–{end}"
        theory = float(dist.cdf(end) - dist.cdf(start - 1))
        bins.append((label, theory, (samples >= start) & (samples <= end)))
    return bins


def _continuous_bins(dist, samples):
    low = float(min(samples.min(), dist.ppf(0.001)))
    high = float(max(samples.max(), dist.ppf(0.999)))
    edges = np.linspace(low, high, 21)
    bins = []
    for i in range(20):
        a, b = edges[i], edges[i + 1]
        inside = (samples >= a) & ((samples <= b) if i == 19 else (samples < b))
        bins.append((f"{fmt(a, 2)} – {fmt(b, 2)}", float(dist.cdf(b) - dist.cdf(a)), inside))
    return bins


def _midpoint(label):
    low, high = (float(part) for part in label.split(" – "))
    return fmt((low + high) / 2, 2)


def _event_mask(samples, discrete, mode, values):
    if discrete:
        k = values["k"]
        return {"eq": samples == k, "le": samples <= k, "ge": samples >= k}[mode]
    if mode == "between":
        return (samples >= values["x1"]) & (samples <= values["x2"])
    return samples <= values["x"] if mode == "le" else samples >= values["x"]


def simulate(data):
    module, params, mode, values = read_request(data)
    trials = get_number(data, "trials", "Jumlah percobaan", integer=True, low=1, high=MAX_TRIALS)
    if data.get("seed") in (None, ""):
        seed = secrets.randbelow(2**31)
    else:
        seed = get_number(data, "seed", "Seed", integer=True, low=0, high=2**31)

    discrete = module.INFO["kind"] == "diskrit"
    dist = module.frozen(params)
    rng = np.random.default_rng(seed)
    samples = np.asarray(dist.rvs(size=trials, random_state=rng))

    bins = (_discrete_bins if discrete else _continuous_bins)(dist, samples)
    checkpoints = np.unique(np.linspace(1, trials, min(trials, FRAMES)).astype(int))
    bin_running = [np.cumsum(inside)[checkpoints - 1] for _, _, inside in bins]
    event_running = np.cumsum(_event_mask(samples, discrete, mode, values))[checkpoints - 1]

    frames = []
    for j, count in enumerate(checkpoints):
        frames.append({
            "n": int(count),
            "relative": [float(series[j] / count) for series in bin_running],
            "event": float(event_running[j] / count),
        })

    table = []
    for label, theory, inside in bins:
        freq = int(inside.sum())
        table.append({"label": label, "frequency": freq, "relative": freq / trials, "theory": theory})

    theory_event = probability_of(dist, discrete, mode, values)
    empirical_event = float(event_running[-1] / trials)
    theory_mean, theory_var = dist.stats(moments="mv")

    return {
        "distribution": module.INFO["id"],
        "name": module.INFO["name"],
        "trials": trials,
        "seed": seed,
        "label": event_label(discrete, mode, values),
        "theory_event": theory_event,
        "empirical_event": empirical_event,
        "difference": abs(theory_event - empirical_event),
        "theory_mean": float(theory_mean),
        "theory_variance": float(theory_var),
        "empirical_mean": float(samples.mean()),
        "empirical_variance": float(samples.var()),
        # Grafik kontinu memakai titik tengah kelas agar label sumbu tidak bertumpuk
        "labels": [label for label, _, _ in bins] if discrete else [_midpoint(label) for label, _, _ in bins],
        "ranges": [label for label, _, _ in bins],
        "axis_title": "nilai" if discrete else "titik tengah kelas",
        "theory": [theory for _, theory, _ in bins],
        "frames": frames,
        "table": table,
        "first_samples": [fmt(v, 3) for v in samples[:30]],
    }
