"""Aşama 1 — Envanter.

İki adım:
  tara  : her resmi bir kez okur (SHA-256, ölçü, EXIF, dHash, belge sinyali) → data/ham.jsonl
          (önbellek; yol+boyut+mtime değişmediyse yeniden okunmaz, yarıda kalırsa kaldığı yerden sürer)
  derle : ham.jsonl + kurallar + istisnalar → data/envanter.json + envanter.csv + rapor
          (ucuz; kural/eşik değişince sadece bu çalışır)

  python envanter.py            → tara + derle
  python envanter.py --derle    → sadece derle
Kaynağa yazmaz.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import os
import re
import sys
import time
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path

from ortak import (DATA, KAYNAK, RESIM_UZANTI, json_oku, json_yaz, proje_ayristir,
                   proje_sira_anahtari, tarih_belirle, tr_norm, uzun)

HAM = DATA / "ham.jsonl"


# ================================================================ tara
def _lap_ort(g) -> float:
    """Gri resmin Laplace mutlak ortalaması (ince detay miktarı)."""
    from PIL import ImageFilter
    lap = ImageFilter.Kernel((3, 3), (0, 1, 0, 1, -4, 1, 0, 1, 0), scale=1, offset=128)
    h = g.filter(lap).histogram()
    return sum(abs(i - 128) * c for i, c in enumerate(h)) / sum(h)


def _keskinlik(veri: bytes) -> dict:
    """Uzun kenar 1024 ve 512'ye indirilmiş gri resimde Laplace ortalaması.
    keskin     : 1024'teki detay (sahneye bağlı; düz duvar/gökyüzü de düşük çıkar)
    keskin_oran: 1024 / 512 — büyütülmüş, bulanık, yakınlaştırılmış resimde 1024'te detay yoktur, oran düşer.
    Döndürmeden bağımsız, EXIF'e gerek yok."""
    from PIL import Image
    im = Image.open(io.BytesIO(veri))
    if im.format == "JPEG":
        im.draft("L", (1024, 1024))
    im = im.convert("L")

    def indir(u):
        o = u / max(im.size)
        return im.resize((max(1, round(im.width * o)), max(1, round(im.height * o))), Image.LANCZOS) if o < 1 else im
    a, b = _lap_ort(indir(1024)), _lap_ort(indir(512))
    return {"keskin": round(a, 2), "keskin_oran": round(a / max(b, 1e-6), 3)}


def _oku(tam: str, rel: str, boyut: int, mtime: int) -> dict:
    from PIL import Image, ImageOps
    import pillow_heif
    pillow_heif.register_heif_opener()

    kayit = {"yol": rel, "boyut": boyut, "mtime": mtime}
    try:
        with open(tam, "rb") as f:
            veri = f.read()
        kayit["sha"] = hashlib.sha256(veri).hexdigest()
        im = Image.open(io.BytesIO(veri))
        kayit["w"], kayit["h"] = im.size
        kayit["bicim"] = im.format
        ex = im.getexif()
        kayit["orient"] = int(ex.get(274, 1) or 1)
        alt = ex.get_ifd(0x8769)
        kayit["exif_dt"] = alt.get(36867) or alt.get(36868)
        kayit["model"] = " ".join(str(x).strip("\x00 ") for x in (ex.get(271), ex.get(272)) if x) or None
        if im.format == "JPEG":
            im.draft("RGB", (160, 160))
        im = ImageOps.exif_transpose(im)
        im = im.convert("RGB")
        # dHash (64 bit), döndürülmüş resim üzerinden
        g = im.convert("L").resize((9, 8), Image.LANCZOS)
        p = list(g.getdata())
        bitler = 0
        for sat in range(8):
            for sut in range(8):
                bitler = (bitler << 1) | (p[sat * 9 + sut] > p[sat * 9 + sut + 1])
        kayit["dhash"] = f"{bitler:016x}"
        # belge sinyali: beyaz + renksiz piksel oranı ve ortalama renk doygunluğu
        k = im.resize((48, 48), Image.BILINEAR)
        beyaz = 0
        renk = 0
        for r, gg, b in k.getdata():
            mx, mn = max(r, gg, b), min(r, gg, b)
            renk += mx - mn
            if mn > 185 and mx - mn < 30:
                beyaz += 1
        n = 48 * 48
        kayit["beyaz_oran"] = round(beyaz / n, 3)
        kayit["renk"] = round(renk / n, 1)
        kayit.update(_keskinlik(veri))
    except Exception as e:  # bozuk / okunamayan dosya kayda geçer, akış durmaz
        kayit["hata"] = f"{type(e).__name__}: {e}"[:200]
    return kayit


def tara(kaynak: Path, isci: int):
    kok = uzun(kaynak)
    onceki = {}
    if HAM.exists():
        with open(HAM, encoding="utf-8") as f:
            for satir in f:
                try:
                    k = json.loads(satir)
                    onceki[k["yol"]] = k
                except json.JSONDecodeError:
                    pass
    isler, tut = [], {}
    for dp, dn, fn in os.walk(kok):
        dn.sort()
        for ad in sorted(fn):
            if os.path.splitext(ad)[1].lower() not in RESIM_UZANTI:
                continue
            tam = os.path.join(dp, ad)
            rel = os.path.relpath(tam, kok)
            st = os.stat(tam)
            o = onceki.get(rel)
            if (o and o["boyut"] == st.st_size and o["mtime"] == st.st_mtime_ns and "hata" not in o
                    and "keskin" in o):  # keskinlik sonradan eklendi; eski kayıtlar yeniden okunur
                tut[rel] = o
            else:
                isler.append((tam, rel, st.st_size, st.st_mtime_ns))
    print(f"tara: {len(tut)} önbellekte, {len(isler)} okunacak", flush=True)
    # önbelleği güncel haliyle yeniden yaz, yeniler eklendikçe sona eklenir
    with open(HAM, "w", encoding="utf-8") as f:
        for k in tut.values():
            f.write(json.dumps(k, ensure_ascii=False) + "\n")
    if not isler:
        return
    t0 = time.time()
    with open(HAM, "a", encoding="utf-8") as f, ProcessPoolExecutor(isci) as ex:
        gelecek = [ex.submit(_oku, *i) for i in isler]
        for i, g in enumerate(as_completed(gelecek), 1):
            f.write(json.dumps(g.result(), ensure_ascii=False) + "\n")
            if i % 500 == 0 or i == len(isler):
                f.flush()
                gecen = time.time() - t0
                print(f"  {i}/{len(isler)}  {gecen:.0f} sn  (~{gecen / i * (len(isler) - i):.0f} sn kaldı)", flush=True)


# ================================================================ derle
def _hamming(a: int, b: int) -> int:
    return (a ^ b).bit_count()


def _kategori(klasorler, kurallar, istisna_klasor, rel_klasor):
    for onek, kat in istisna_klasor.items():
        if rel_klasor == onek or rel_klasor.startswith(onek.rstrip("\\/") + os.sep):
            return kat, "istisna"
    desenler = {k: [re.compile(d) for d in v] for k, v in kurallar["kategoriler"].items()}
    for kat in kurallar["sira"]:
        for parca in klasorler:
            n = tr_norm(parca)
            for d in desenler[kat]:
                if d.search(n):
                    return kat, parca
    return "foto", None


def derle(kaynak: Path):
    kurallar = json_oku(DATA / "siniflama_kurallari.json")
    istisna = json_oku(DATA / "istisnalar.json", {"klasor": {}, "dosya": {}})
    ham = []
    with open(HAM, encoding="utf-8") as f:
        for satir in f:
            ham.append(json.loads(satir))
    # aynı yol birden çok kez yazılmışsa sonuncusu geçerli
    ham = list({k["yol"]: k for k in ham}.values())

    kok = uzun(kaynak)
    proje_klasorleri = sorted(d for d in os.listdir(kok) if os.path.isdir(os.path.join(kok, d)))
    projeler = {}
    for d in proje_klasorleri:
        p = proje_ayristir(d)
        p["klasor"] = d
        projeler[d] = p

    esik_belge = kurallar.get("icerik_belge", {})
    dusuk = kurallar.get("dusuk_cozunurluk_px", 1200)
    bulanik_max = kurallar.get("bulanik_oran_max")
    bulanik_degil = set(istisna.get("bulanik_degil", []))
    resimler = []
    kat_cache = {}
    for k in ham:
        parcalar = k["yol"].split(os.sep)
        proje, klasorler, ad = parcalar[0], parcalar[1:-1], parcalar[-1]
        rel_klasor = os.sep.join(parcalar[:-1])
        if rel_klasor not in kat_cache:
            kat_cache[rel_klasor] = _kategori(klasorler, kurallar, istisna.get("klasor", {}), rel_klasor)
        kat, neden = kat_cache[rel_klasor]
        r = {
            "id": (k.get("sha") or hashlib.sha256(k["yol"].encode()).hexdigest())[:12],
            "proje": proje,
            "yol": k["yol"],
            "klasor": os.sep.join(klasorler),
            "ad": ad,
            "kategori": kat,
            "kategori_nedeni": neden,
            "bayrak": [],
        }
        if "hata" in k:
            r["bayrak"].append("bozuk")
            r["hata"] = k["hata"]
            r["tarih"], r["tarih_kaynak"] = tarih_belirle(None, ad, klasorler)
            resimler.append(r)
            continue
        w, h = k["w"], k["h"]
        if k.get("orient", 1) in (5, 6, 7, 8):
            w, h = h, w
        r.update(w=w, h=h, sha=k["sha"], dhash=k["dhash"], model=k.get("model"),
                 beyaz_oran=k["beyaz_oran"], renk=k["renk"], heic=k.get("bicim") == "HEIF",
                 keskin=k.get("keskin"), keskin_oran=k.get("keskin_oran"))
        r["tarih"], r["tarih_kaynak"] = tarih_belirle(k.get("exif_dt"), ad, klasorler)
        if max(w, h) < dusuk:
            r["bayrak"].append("dusuk_cozunurluk")
        if k.get("bicim") == "PNG":
            r["bayrak"].append("png")
        if (bulanik_max is not None and r["keskin_oran"] is not None and r["keskin_oran"] < bulanik_max
                and r["id"] not in bulanik_degil):
            r["bayrak"].append("bulanik")
        if (esik_belge.get("beyaz_oran_min") is not None and r["beyaz_oran"] >= esik_belge["beyaz_oran_min"]
                and r["renk"] <= esik_belge["renk_max"]):
            r["bayrak"].append("belge_adayi")
        if r["id"] in istisna.get("dosya", {}):
            r["kategori"], r["kategori_nedeni"] = istisna["dosya"][r["id"]], "istisna"
        resimler.append(r)

    # ---- birebir kopyalar (aynı SHA) — proje içinde tek temsilci
    rapor = {"projeler_arasi_kopya": []}
    sha_grup = defaultdict(list)
    for r in resimler:
        if "sha" in r:
            sha_grup[r["sha"]].append(r)
    kat_oncelik = {"foto": 0, "lojistik": 1, "sorun": 2, "belge": 3}
    for sha, grup in sha_grup.items():
        if len({r["proje"] for r in grup}) > 1:
            rapor["projeler_arasi_kopya"].append(sorted(r["yol"] for r in grup))
        proje_grup = defaultdict(list)
        for r in grup:
            proje_grup[r["proje"]].append(r)
        for pg in proje_grup.values():
            if len(pg) < 2:
                continue
            pg.sort(key=lambda r: (kat_oncelik[r["kategori"]], r["tarih_kaynak"] != "exif", len(r["yol"]), r["yol"]))
            for r in pg[1:]:
                r["kopyasi"] = pg[0]["yol"]

    # projeler arası aynı resim: kartta "başka projede de var" bilgisi
    for sha, grup in sha_grup.items():
        projeler_ = sorted({r["proje"] for r in grup})
        if len(projeler_) > 1:
            for r in grup:
                r["diger_projeler"] = [projeler[p]["kod"] for p in projeler_ if p != r["proje"] and p in projeler]

    # ---- benzerler (dHash) — proje ve kategori içinde, merkez tabanlı (zincirlenmez)
    esik = kurallar.get("benzer_esik")
    zesik = kurallar.get("benzer_zamanli_esik", esik)
    zdk = kurallar.get("benzer_zaman_dk", 15)

    def saat(r):
        """Saati bilinen resim için datetime; gün hassasiyetli tarih (klasör, WA0025) için None."""
        if not r["tarih"] or r["tarih_kaynak"] == "klasor" or r["tarih"].endswith("T00:00:00"):
            return None
        return datetime.fromisoformat(r["tarih"])

    def benzer_mi(a, b, m):
        if m <= esik:
            return True
        if m <= zesik:
            ta, tb = a["_saat"], b["_saat"]
            return ta is not None and tb is not None and abs((ta - tb).total_seconds()) <= zdk * 60
        return False

    if esik is not None:
        kume_grup = defaultdict(list)
        for r in resimler:
            # bulanıklar gizlenir; kümeye girerse keskin bir benzeri onun arkasında kaybolabilir
            if "dhash" in r and "kopyasi" not in r and "bulanik" not in r["bayrak"]:
                r["_saat"] = saat(r)
                kume_grup[(r["proje"], r["kategori"])].append(r)
        for grup in kume_grup.values():
            grup.sort(key=lambda r: (-(r["w"] * r["h"]), r["tarih_kaynak"] != "exif", r["yol"]))
            hs = [int(r["dhash"], 16) for r in grup]
            atandi = [False] * len(grup)
            for i, r in enumerate(grup):
                if atandi[i]:
                    continue
                atandi[i] = True
                uyeler = [j for j in range(i + 1, len(grup))
                          if not atandi[j] and benzer_mi(r, grup[j], _hamming(hs[i], hs[j]))]
                for j in uyeler:
                    atandi[j] = True
                    grup[j]["benzeri"] = r["id"]
                if uyeler:
                    r["benzer_sayisi"] = len(uyeler)
    for r in resimler:
        r.pop("_saat", None)

    # ---- sıralama: proje kronolojik; proje içinde tarih, sonra yol
    sirali_proje = sorted(projeler.values(), key=proje_sira_anahtari)
    proje_index = {p["klasor"]: i for i, p in enumerate(sirali_proje)}
    resimler.sort(key=lambda r: (proje_index.get(r["proje"], 9999), r["tarih"] is None, r["tarih"] or "", r["yol"]))

    for p in sirali_proje:
        rs = [r for r in resimler if r["proje"] == p["klasor"]]
        gorunur = [r for r in rs if "kopyasi" not in r and "bozuk" not in r["bayrak"] and "bulanik" not in r["bayrak"]]
        p["sayi"] = {
            "toplam": len(rs),
            "kopya": sum("kopyasi" in r for r in rs),
            "bozuk": sum("bozuk" in r["bayrak"] for r in rs),
            "bulanik": sum("bulanik" in r["bayrak"] for r in rs),
            **{k: sum(r["kategori"] == k for r in gorunur) for k in ("foto", "belge", "sorun", "lojistik")},
        }

    # ---- proje_kodlari.json çapraz kontrolü (sadece rapor)
    sozluk_yolu = Path(os.environ.get("PROJE_KODLARI_JSON", str(DATA / "proje_kodlari.json")))
    sozluk = json_oku(sozluk_yolu, {}) or {}
    rapor["sozlukte_olmayan_kod"] = [p["kod"] for p in sirali_proje if p["kod"] not in sozluk]
    rapor["ad_farkli"] = [
        {"kod": p["kod"], "klasor": p["ad"], "sozluk": sozluk[p["kod"]]}
        for p in sirali_proje
        if p["kod"] in sozluk and tr_norm(re.sub(r"\W", "", sozluk[p["kod"]])) not in tr_norm(re.sub(r"\W", "", p["ad"]))
    ]

    rapor["toplam"] = len(resimler)
    rapor["kategori"] = dict(Counter(r["kategori"] for r in resimler if "kopyasi" not in r))
    rapor["kopya"] = sum("kopyasi" in r for r in resimler)
    rapor["benzer_gizli"] = sum("benzeri" in r for r in resimler)
    rapor["bozuk"] = [r["yol"] for r in resimler if "bozuk" in r["bayrak"]]
    rapor["bulanik"] = [f"{r['id']}  {r['keskin_oran']}  {r['yol']}" for r in resimler if "bulanik" in r["bayrak"]]
    rapor["tarih_kaynak"] = dict(Counter(r["tarih_kaynak"] or "yok" for r in resimler))
    rapor["heic"] = sum(bool(r.get("heic")) for r in resimler)
    rapor["kategori_klasorleri"] = sorted(
        {f"{v[0]:8} ← {k}" for k, v in kat_cache.items() if v[0] != "foto"})

    json_yaz(DATA / "envanter.json", {
        "olusturma": datetime.now().isoformat(timespec="seconds"),
        "kaynak": str(kaynak),
        "kurallar": {"benzer_esik": esik, "benzer_zamanli_esik": zesik, "benzer_zaman_dk": zdk,
                     "icerik_belge": esik_belge, "bulanik_oran_max": bulanik_max},
        "projeler": sirali_proje,
        "resimler": resimler,
    }, girinti=None)
    json_yaz(DATA / "envanter_rapor.json", rapor)
    alanlar = ["id", "proje", "klasor", "ad", "kategori", "tarih", "tarih_kaynak", "w", "h",
               "kopyasi", "benzeri", "benzer_sayisi", "bayrak"]
    with open(DATA / "envanter.csv", "w", encoding="utf-8-sig", newline="") as f:
        yz = csv.DictWriter(f, alanlar, extrasaction="ignore", delimiter=";")
        yz.writeheader()
        for r in resimler:
            yz.writerow({**r, "bayrak": ",".join(r["bayrak"])})

    print(f"derle: {len(resimler)} resim, {len(sirali_proje)} proje")
    print(f"  kategori (kopyasız): {rapor['kategori']}")
    print(f"  birebir kopya: {rapor['kopya']} · benzer (gizli): {rapor['benzer_gizli']} · bozuk: {len(rapor['bozuk'])}"
          f" · bulanık/pikselli (gizli): {len(rapor['bulanik'])}")
    print(f"  tarih kaynağı: {rapor['tarih_kaynak']} · HEIC: {rapor['heic']}")
    print(f"  projeler arası aynı resim: {len(rapor['projeler_arasi_kopya'])} grup")
    print(f"  sözlükte olmayan kod: {rapor['sozlukte_olmayan_kod']}")
    print(f"  sözlükle adı farklı: {len(rapor['ad_farkli'])}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--kaynak", default=str(KAYNAK))
    ap.add_argument("--derle", action="store_true", help="taramayı atla, sadece derle")
    ap.add_argument("--isci", type=int, default=max(1, (os.cpu_count() or 4) - 2))
    a = ap.parse_args()
    kaynak = Path(a.kaynak)
    if not a.derle:
        tara(kaynak, a.isci)
    derle(kaynak)


if __name__ == "__main__":
    sys.exit(main())
