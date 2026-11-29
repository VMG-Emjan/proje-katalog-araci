"""Katalog betiklerinin ortak yolları ve yardımcıları. Kaynak klasörlere hiçbir betik yazmaz."""
import json
import os
from functools import lru_cache
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent            # .../katalog
# Çalışma kökü (proje fotoğrafları, seçimler, ürün görselleri). Ortam değişkeniyle verilebilir.
CALISMA = Path(os.environ.get("KATALOG_CALISMA", KOK.parent / "ornek-veri"))   # varsayılan: depodaki uydurma örnek
VERI = KOK / "veri"
GORSEL = KOK / "gorseller"
CIKTI = KOK / "cikti"

PROJELER = CALISMA / "Projeler"
if not PROJELER.exists():  # alternatif klasör adı
    PROJELER = CALISMA / "Proje Resimleri"
ENVANTER = CALISMA / "Katalog" / "data" / "envanter.json"
FINAL = CALISMA / "Katalog Seçimler" / "FİNAL.json"
KAPAK_GENEL = CALISMA / "Katalog Seçimler" / "KAPAK GENEL.json"
URUN_GORSELLERI = CALISMA / "Ürün Görselleri"
# Firma bilgisi + proje künyeleri (web sitesinden dışa aktarılmış JSON)
FIRMA_JSON = Path(os.environ.get("FIRMA_JSON", str(CALISMA / "veri" / "firma.json")))

_B = chr(92)
# Ağ paylaşımı (ör. <PAYLASIM_YOLU>). Ortam değişkeni PAYLASIM_YOLU ile verilir; yoksa boş (yerel çalışma).
SUNUCU = os.environ.get("PAYLASIM_YOLU", "")
KURUMSAL = SUNUCU + "kurumsal" + _B
ESKI_KATALOG = KOK.parent / "eski-katalog.pdf"
TANITIM_2023 = KOK.parent / "eski-tanitim.pdf"
TANITIM_2023_HQ = KURUMSAL + "Katalog" + _B + "tanitim_2023.pdf"

DRONE_MODELLERI = ("L1D", "FC")


def oku_json(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def yaz_json(p, veri):
    Path(p).parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(veri, f, ensure_ascii=False, indent=1)


@lru_cache(maxsize=1)
def envanter():
    e = oku_json(ENVANTER)
    return {r["id"]: r for r in e["resimler"]}


@lru_cache(maxsize=1)
def final_secim():
    return oku_json(FINAL)["projeler"]


@lru_cache(maxsize=1)
def kapaklar():
    return {k: v["kapak"] for k, v in oku_json(KAPAK_GENEL)["projeler"].items() if v.get("kapak")}


def drone_mu(r):
    return (r.get("model") or "").startswith(DRONE_MODELLERI) or r["ad"].upper().startswith("DJI")


def puan(r):
    """Katalog için görsel puanı: çözünürlük + keskinlik + drone; bulanık/düşük çözünürlük cezalı."""
    uzun = max(r["w"], r["h"])
    p = min(uzun, 5500) / 5500 * 50 + (r.get("keskin_oran") or 0) * 30
    if drone_mu(r):
        p += 8
    if r["w"] < r["h"]:
        p -= 6                                   # yatay kadraj sayfa düzenine daha uygun
    if "bulanik" in r["bayrak"]:
        p -= 60
    if "dusuk_cozunurluk" in r["bayrak"]:
        p -= 25
    return round(p, 1)


def adaylar(kod, yalniz_secilen=True):
    """Projenin FİNAL seçimindeki görseller, benzer gruplarından tekilleştirilip puana göre sıralı."""
    env = envanter()
    ids = final_secim().get(kod, {}).get("secilen", []) if yalniz_secilen else [i for i, r in env.items() if r["proje"].startswith(kod)]
    rs = [env[i] for i in ids if i in env and "bozuk" not in env[i]["bayrak"]]
    rs.sort(key=puan, reverse=True)
    goruldu, sonuc = set(), []
    for r in rs:
        grup = r.get("benzeri") or r["id"]       # benzeri: grubun temsilci görselinin id'si
        if grup in goruldu:
            continue
        goruldu.add(grup)
        sonuc.append(r)
    return sonuc


def kaynak_yol(r):
    return PROJELER / r["yol"]
