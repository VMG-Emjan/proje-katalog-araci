"""Aşama 3 — Önizlemeler: ızgara (k) ve büyük görünüm (b) için WebP.

  python onizleme.py --ornek 200     → rastgele 200 resimde boyut ölçer, paket boyutunu tahmin eder
  python onizleme.py                 → hepsini üretir (önbellekte olan atlanır)

Önbellek: _onbellek/<tur><boy>q<kalite>/<id>.webp — parametre değişirse yeni klasör, karışmaz.
Birebir kopyalar (kopyasi) ve bozuk dosyalar için üretilmez. EXIF döndürme uygulanır.
"""
from __future__ import annotations

import argparse
import os
import random
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed

from ortak import DATA, KAYNAK, ONBELLEK, json_oku, uzun

VARSAYILAN = {"k_boy": 480, "k_kalite": 62, "b_boy": 1152, "b_kalite": 64}


def klasor_adlari(p):
    return f"k{p['k_boy']}q{p['k_kalite']}", f"b{p['b_boy']}q{p['b_kalite']}"


def _uret(kaynak_yol: str, hedefler: list):
    """hedefler: [(dosya, uzun_kenar, kalite)] — büyükten küçüğe."""
    from PIL import Image, ImageOps
    import pillow_heif
    pillow_heif.register_heif_opener()
    try:
        im = Image.open(uzun(kaynak_yol))
        if im.format == "JPEG":
            en_buyuk = max(h[1] for h in hedefler)
            im.draft("RGB", (en_buyuk, en_buyuk))
        im = ImageOps.exif_transpose(im)
        if im.mode not in ("RGB", "L"):
            im = im.convert("RGB")
        boyutlar = []
        for dosya, kenar, kalite in hedefler:
            k = im.copy()
            k.thumbnail((kenar, kenar), Image.LANCZOS)
            os.makedirs(os.path.dirname(dosya), exist_ok=True)
            tmp = dosya + ".tmp"
            k.save(tmp, "WEBP", quality=kalite, method=4)
            os.replace(tmp, dosya)
            boyutlar.append(os.path.getsize(dosya))
        return boyutlar, None
    except Exception as e:
        return None, f"{type(e).__name__}: {e}"[:200]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ornek", type=int, default=0)
    ap.add_argument("--isci", type=int, default=max(1, (os.cpu_count() or 4) - 2))
    for k, v in VARSAYILAN.items():
        ap.add_argument("--" + k.replace("_", "-"), type=int, default=v)
    a = ap.parse_args()
    p = {k: getattr(a, k) for k in VARSAYILAN}
    kk, bk = klasor_adlari(p)

    env = json_oku(DATA / "envanter.json")
    hedef = [r for r in env["resimler"] if "kopyasi" not in r and "bozuk" not in r["bayrak"]]
    if a.ornek:
        hedef = random.Random(42).sample(hedef, min(a.ornek, len(hedef)))
    isler = []
    for r in hedef:
        kd, bd = str(ONBELLEK / kk / f"{r['id']}.webp"), str(ONBELLEK / bk / f"{r['id']}.webp")
        gerek = [(d, kenar, kal) for d, kenar, kal in ((bd, p["b_boy"], p["b_kalite"]), (kd, p["k_boy"], p["k_kalite"]))
                 if not os.path.exists(d)]
        if gerek:
            isler.append((r, gerek))
    print(f"{len(hedef)} resim, {len(hedef) - len(isler)} önbellekte, {len(isler)} üretilecek · {kk} / {bk}", flush=True)

    hatalar = []
    t0 = time.time()
    with ProcessPoolExecutor(a.isci) as ex:
        gel = {ex.submit(_uret, str(KAYNAK / r["yol"]), g): r for r, g in isler}
        for i, g in enumerate(as_completed(gel), 1):
            _, hata = g.result()
            if hata:
                hatalar.append((gel[g]["yol"], hata))
            if i % 500 == 0 or i == len(isler):
                gecen = time.time() - t0
                print(f"  {i}/{len(isler)}  {gecen:.0f} sn  (~{gecen / i * (len(isler) - i):.0f} sn kaldı)", flush=True)

    # boyut ölçümü (önbellekteki gerçek dosyalardan)
    def top(klasor):
        n = s = 0
        for r in hedef:
            f = ONBELLEK / klasor / f"{r['id']}.webp"
            if f.exists():
                n += 1
                s += f.stat().st_size
        return n, s
    (kn, ks), (bn, bs) = top(kk), top(bk)
    tum = sum(1 for r in env["resimler"] if "kopyasi" not in r and "bozuk" not in r["bayrak"])
    print(f"ızgara : {kn} dosya, ort {ks / max(1, kn) / 1024:.0f} KB, toplam {ks / 2**20:.0f} MB")
    print(f"büyük  : {bn} dosya, ort {bs / max(1, bn) / 1024:.0f} KB, toplam {bs / 2**20:.0f} MB")
    if a.ornek:
        tahmin = (ks / max(1, kn) + bs / max(1, bn)) * tum / 2**20
        print(f"TAHMİN: {tum} resim için paket ≈ {tahmin:.0f} MB")
    print(f"hata: {len(hatalar)}")
    for y, h in hatalar[:20]:
        print("  ", y, h)
    return 1 if hatalar else 0


if __name__ == "__main__":
    sys.exit(main())
