"""Alat bantu bersama: validasi input dan format angka."""
import math


class ValidationError(ValueError):
    """Input pengguna tidak valid. Pesannya langsung ditampilkan ke pengguna."""


def get_number(data, key, label, integer=False, low=None, high=None, low_open=False):
    """Ambil satu angka dari input lalu periksa batasnya.

    low_open=True berarti nilai harus LEBIH BESAR dari low (tidak boleh sama).
    """
    raw = data.get(key) if isinstance(data, dict) else None
    if raw is None or str(raw).strip() == "":
        raise ValidationError(f"{label} belum diisi.")
    if isinstance(raw, bool):
        raise ValidationError(f"{label} harus berupa angka.")
    try:
        # Koma desimal ala Indonesia (0,25) diterima juga.
        value = float(str(raw).strip().replace(",", "."))
    except (ValueError, OverflowError):
        raise ValidationError(f"{label} harus berupa angka.") from None
    if not math.isfinite(value):
        raise ValidationError(f"{label} harus berupa angka berhingga (bukan NaN/tak hingga).")
    if integer:
        if value != int(value):
            raise ValidationError(f"{label} harus bilangan bulat.")
        value = int(value)
    if low is not None:
        if low_open and value <= low:
            raise ValidationError(f"{label} harus lebih besar dari {fmt(low)}.")
        if not low_open and value < low:
            raise ValidationError(f"{label} tidak boleh kurang dari {fmt(low)}.")
    if high is not None and value > high:
        raise ValidationError(f"{label} tidak boleh lebih dari {fmt(high)}.")
    return value


def fmt(value, digits=6):
    """Ubah angka menjadi teks ringkas, contoh 0.2500000 menjadi 0.25."""
    if value is None:
        return "-"
    value = float(value)
    if math.isinf(value):
        return "tak hingga"
    if math.isnan(value):
        return "tidak terdefinisi"
    if value == int(value) and abs(value) < 1e12:
        return str(int(value))
    if value != 0 and (abs(value) < 1e-4 or abs(value) >= 1e9):
        return f"{value:.4e}"
    return f"{value:.{digits}f}".rstrip("0").rstrip(".")


def param(name, label, default, step="any", hint=""):
    """Deskripsi satu kolom input. Dipakai frontend untuk membuat form."""
    return {"name": name, "label": label, "default": default, "step": step, "hint": hint}
