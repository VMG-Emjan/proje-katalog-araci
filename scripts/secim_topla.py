"""Aşama 6 — Dönüş: seçim dosyası → Seçilenler\\<kod - ad>\\ altına seçilen ORİJİNALLER.

  python secim_topla.py "Seçimler\\secimler_Ad-Soyad_2026-09-20_1530.json"
  python secim_topla.py <dosya> --uzerine-yaz     (Seçilenler doluysa temizleyip yeniden kurar)

Adlandırma: '<kod> - 00 KAPAK - <orijinal ad>', sonra '<kod> - 01 - <orijinal ad>' … (tarih sırası).
HEIC'in yanına aynı adla .jpg de yazılır. Her kopyanın SHA-256'sı envanterle karşılaştırılır.
'katalogda_yok' projeler kopyalanmaz. Kaynağa yazmaz.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import shutil
import sys
from pathlib import Path

from ortak import DATA, KAYNAK, KOK, json_oku, uzun
from paketle import gorunur_resimler, paket_ozeti

HEDEF = KOK / "Seçilenler"
YASAK = '<>:"/\\|?*'


def temiz(s: str) -> str:
    return "".join("_" if c in YASAK else c for c in s).strip(" .")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dosya")
    ap.add_argument("--hedef", default=str(HEDEF))
    ap.add_argument("--uzerine-yaz", action="store_true")
    a = ap.parse_args()

    secim = json.loads(Path(a.dosya).read_text(encoding="utf-8"))
    if secim.get("arac") != "Katalog Seçim Masası":
        print("DUR: bu bir Katalog Seçim Masası dosyası değil.")
        return 2
    env = json_oku(DATA / "envanter.json")
    ozet = paket_ozeti(env)
    uyarilar = []
    if not str(secim.get("paket", "")).endswith(ozet):
        uyarilar.append(f"paket farklı: dosya {secim.get('paket')} · envanter …-{ozet} (eşleşen kimlikler kullanılır)")

    hedef = Path(a.hedef)
    if hedef.exists() and any(hedef.iterdir()):
        if not a.uzerine_yaz:
            print(f"DUR: {hedef} dolu. Yeniden kurmak için --uzerine-yaz.")
            return 3
        assert KOK in hedef.parents, hedef
        shutil.rmtree(hedef)
    hedef.mkdir(parents=True, exist_ok=True)

    proje_kod = {p["klasor"]: p for p in env["projeler"]}
    kayit = {}  # (kod, id) → envanter kaydı
    for r in gorunur_resimler(env):
        kayit[(proje_kod[r["proje"]]["kod"], r["id"])] = r

    satirlar, kopyalanan, hash_hata = [], 0, []
    import pillow_heif
    from PIL import Image, ImageOps
    pillow_heif.register_heif_opener()

    for kod, ps in secim["projeler"].items():
        p = next((x for x in env["projeler"] if x["kod"] == kod), None)
        if p is None:
            uyarilar.append(f"{kod}: envanterde yok, atlandı")
            continue
        secilen = ps.get("secilen") or []
        bilinmeyen = [i for i in secilen if (kod, i) not in kayit]
        if bilinmeyen:
            uyarilar.append(f"{kod}: {len(bilinmeyen)} seçim envanterde bulunamadı")
        satirlar.append({"kod": kod, "ad": p["ad"], "durum": ps.get("durum"), "secili": len(secilen),
                         "kapak": ps.get("kapak_dosya") or "", "not": ps.get("not") or ""})
        if ps.get("durum") == "incelendi" and not secilen:
            uyarilar.append(f"{kod}: incelendi ama hiç seçim yok")
        if ps.get("durum") == "incelendi" and secilen and not ps.get("kapak"):
            uyarilar.append(f"{kod}: incelendi ama kapak yok")
        if ps.get("durum") == "katalogda_yok":
            if secilen:
                uyarilar.append(f"{kod}: katalogda yok işaretli, {len(secilen)} seçim kopyalanmadı")
            continue
        if not secilen:
            continue
        klasor = hedef / temiz(f"{kod} - {p['ad']}")
        klasor.mkdir(parents=True, exist_ok=True)
        sirali = [i for i in secilen if i == ps.get("kapak")] + [i for i in secilen if i != ps.get("kapak")]
        no = 0
        for i in sirali:
            r = kayit.get((kod, i))
            if r is None:
                continue
            on = f"{kod} - 00 KAPAK - " if i == ps.get("kapak") else f"{kod} - {(no := no + 1):02d} - "
            hedef_dosya = klasor / temiz(on + r["ad"])
            shutil.copy2(uzun(KAYNAK / r["yol"]), uzun(hedef_dosya))
            with open(uzun(hedef_dosya), "rb") as f:
                if hashlib.sha256(f.read()).hexdigest() != r["sha"]:
                    hash_hata.append(str(hedef_dosya))
            kopyalanan += 1
            if r.get("heic"):
                im = ImageOps.exif_transpose(Image.open(uzun(KAYNAK / r["yol"]))).convert("RGB")
                im.save(uzun(hedef_dosya.with_suffix(".jpg")), "JPEG", quality=92)

    with open(hedef / "ozet.csv", "w", encoding="utf-8-sig", newline="") as f:
        y = csv.DictWriter(f, ["kod", "ad", "durum", "secili", "kapak", "not"], delimiter=";")
        y.writeheader()
        y.writerows(satirlar)
    shutil.copy2(a.dosya, hedef / "_secim_dosyasi.json")

    o = secim.get("ozet", {})
    print(f"seçen: {secim.get('secen') or '(adsız)'} · {secim.get('tarih')}")
    print(f"özet: {o}")
    print(f"kopyalanan: {kopyalanan} dosya · hash uyuşmazlığı: {len(hash_hata)}")
    for u in uyarilar:
        print("  UYARI:", u)
    for h in hash_hata:
        print("  HASH:", h)
    print(f"  → {hedef}")
    return 2 if hash_hata else (1 if uyarilar else 0)


if __name__ == "__main__":
    sys.exit(main())
