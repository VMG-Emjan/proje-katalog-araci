"""Katalog betiklerinin ortak yardımcıları: yollar, Türkçe normalize, proje kodu, tarih çıkarımı."""
from __future__ import annotations

import json
import os
import re
import unicodedata
from datetime import datetime
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
KAYNAK = Path(os.environ.get("KATALOG_KAYNAK", KOK.parent / "Projeler"))  # proje fotoğraf klasörlerinin kökü
DATA = KOK / "data"
ONBELLEK = KOK / "_onbellek"
DAGITIM = KOK / "Dağıtım" / "Katalog Seçim"

RESIM_UZANTI = {".jpg", ".jpeg", ".png", ".heic"}


def uzun(p) -> str:
    """Windows MAX_PATH'i aşan yollar için \\\\?\\ öneki."""
    s = os.path.abspath(str(p))
    if os.name == "nt" and not s.startswith("\\\\?\\"):
        return "\\\\?\\" + s
    return s


_TR = str.maketrans("İIıŞşĞğÜüÖöÇç", "IIISSGGUUOOCC")


def tr_norm(s: str) -> str:
    """İ/ı/Ş/Ğ/Ü/Ö/Ç → ASCII, birleşik işaretler atılır, büyük harf."""
    s = unicodedata.normalize("NFC", s).translate(_TR)
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c))
    return s.upper()


# ---------------------------------------------------------------- proje kodu
_PROJE = re.compile(r"^\s*([A-Z]{1,3})(\d{2})-(\d+)\s*-?\s*(.*?)\s*$")


def proje_ayristir(klasor: str) -> dict:
    """'PX17-0011 - ORNEK PROJE - SEHIR' → kod, ad, yıl, sıra. Tanınmazsa kod=klasör adı."""
    m = _PROJE.match(klasor)
    if not m:
        return {"kod": klasor, "ad": klasor, "yil": 0, "sira": 0, "onek": ""}
    onek, yy, no, ad = m.groups()
    ad = re.sub(r"\s+", " ", ad).strip(" -")
    ad = re.sub(r"(?<=\S)\((M)\)$", r" (\1)", ad)  # 'KARBON(M)' → 'KARBON (M)'
    return {"kod": f"{onek}{yy}-{no}", "ad": ad, "yil": 2000 + int(yy), "sira": int(no), "onek": onek}


def proje_sira_anahtari(p: dict):
    return (p["yil"], p["sira"], p["onek"], p["kod"])


# ---------------------------------------------------------------- tarih
YIL_MIN, YIL_MAX = 2005, 2027


def _gecerli(y, a, g, s=0, d=0, sn=0):
    try:
        y, a, g, s, d, sn = map(int, (y, a, g, s, d, sn))
        if not (YIL_MIN <= y <= YIL_MAX):
            return None
        return datetime(y, a, g, s, d, sn)
    except ValueError:
        return None


def exif_tarih(deger) -> datetime | None:
    if not deger:
        return None
    m = re.match(r"\s*(\d{4})[:\-](\d{2})[:\-](\d{2})[ T](\d{2}):(\d{2}):(\d{2})", str(deger))
    return _gecerli(*m.groups()) if m else None


_DOSYA_DESEN = [
    # WhatsApp Image YYYY-MM-DD at HH.MM.SS
    re.compile(r"(\d{4})-(\d{2})-(\d{2}) at (\d{2})\.(\d{2})\.(\d{2})"),
    # IMG_20240101_120000, PXL_20240101_120000123, 20240101_120000, Screenshot_20240101-120000
    re.compile(r"(?<!\d)(\d{4})(\d{2})(\d{2})[_\-](\d{2})(\d{2})(\d{2})(?!\d{3,})"),
    # IMG-20231212-WA0025
    re.compile(r"(?:IMG|VID|PTT)-(\d{4})(\d{2})(\d{2})-WA\d+", re.I),
    # 2024-08-02 / 2024.08.02 / 2024_08_02
    re.compile(r"(?<!\d)(\d{4})[.\-_](\d{2})[.\-_](\d{2})(?!\d)"),
]

_KLASOR_DESEN = [
    re.compile(r"(?<!\d)(\d{4})[.\-_](\d{2})[.\-_](\d{2})(?!\d)"),  # 2017.10.17
    re.compile(r"(?<!\d)(\d{2})[.\-_](\d{2})[.\-_](\d{4})(?!\d)"),  # 07.03.2019 (gün.ay.yıl)
]


def dosya_adi_tarih(ad: str) -> datetime | None:
    for d in _DOSYA_DESEN:
        m = d.search(ad)
        if m:
            t = _gecerli(*m.groups())
            if t:
                return t
    return None


def klasor_tarih(parcalar: list[str]) -> datetime | None:
    """En derindeki tarihli klasör kazanır."""
    for parca in reversed(parcalar):
        for i, d in enumerate(_KLASOR_DESEN):
            m = d.search(parca)
            if m:
                g = m.groups()
                t = _gecerli(*g) if i == 0 else _gecerli(g[2], g[1], g[0])
                if t:
                    return t
    return None


def tarih_belirle(exif_dt, dosya_adi: str, klasorler: list[str]):
    """(iso, kaynak) — kaynak: exif | dosya_adi | klasor | None. mtime asla kullanılmaz."""
    for kaynak, t in (
        ("exif", exif_tarih(exif_dt)),
        ("dosya_adi", dosya_adi_tarih(dosya_adi)),
        ("klasor", klasor_tarih(klasorler)),
    ):
        if t:
            return t.isoformat(timespec="seconds"), kaynak
    return None, None


# ---------------------------------------------------------------- json
def json_oku(p: Path, varsayilan=None):
    if not p.exists():
        return varsayilan
    return json.loads(p.read_text(encoding="utf-8"))


def json_yaz(p: Path, veri, girinti=1):
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(p.suffix + ".tmp")
    tmp.write_text(json.dumps(veri, ensure_ascii=False, indent=girinti), encoding="utf-8")
    os.replace(tmp, p)
