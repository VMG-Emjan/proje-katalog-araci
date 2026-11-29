"""Aşama 2 — Ölçüm kapısı: eşikleri gözle doğrulamak için temas sayfaları + sayısal ölçüm.

  python olcum.py benzer    → Hamming mesafe bantlarına göre resim çiftleri (data/olcum/benzer_*.jpg)
  python olcum.py dondurme  → orientation 5-8 olan resimler, döndürülmüş hâlleriyle
  python olcum.py klasor    → 'foto' dışı sınıflanan her klasörden örnekler
  python olcum.py belge     → belge sinyalinin bilinen belge/foto kümelerinde isabeti (sayısal)
  python olcum.py keskin    → keskinlik oranı bantlarına göre büyük ölçek kırpımları (bulanık/pikselli eşiği)
  python olcum.py gizlenen  → bulanık diye gizlenen resimlerin hepsi, id'leriyle (data/olcum/gizlenen_bulanik_*.jpg)
Hepsi data/envanter.json'u okur (envanter.py --derle sonrası).
"""
from __future__ import annotations

import os
import random
import sys
from collections import defaultdict

from PIL import Image, ImageDraw, ImageFont, ImageOps
import pillow_heif

from ortak import DATA, KAYNAK, json_oku, tr_norm, uzun

pillow_heif.register_heif_opener()
CIKTI = DATA / "olcum"
KUCUK = 220


def _font(boy=13):
    for f in ("C:/Windows/Fonts/segoeui.ttf", "C:/Windows/Fonts/arial.ttf"):
        if os.path.exists(f):
            return ImageFont.truetype(f, boy)
    return ImageFont.load_default()


def kucuk_resim(yol: str, boy=KUCUK) -> Image.Image:
    try:
        im = Image.open(uzun(KAYNAK / yol))
        if im.format == "JPEG":
            im.draft("RGB", (boy * 2, boy * 2))
        im = ImageOps.exif_transpose(im).convert("RGB")
        im.thumbnail((boy, boy))
        return im
    except Exception:
        im = Image.new("RGB", (boy, boy), (120, 0, 0))
        return im


def sayfa(hucreler, sutun, dosya, baslik=""):
    """hucreler: [(Image | [Image, Image], etiket)] → tek JPEG."""
    f = _font()
    hw = KUCUK * (2 if hucreler and isinstance(hucreler[0][0], list) else 1) + 8
    hh = KUCUK + 36
    satir = (len(hucreler) + sutun - 1) // sutun
    tuval = Image.new("RGB", (sutun * hw + 10, satir * hh + 34), (245, 245, 245))
    d = ImageDraw.Draw(tuval)
    d.text((8, 6), baslik, fill=(0, 0, 0), font=_font(16))
    for i, (im, etiket) in enumerate(hucreler):
        x, y = 5 + (i % sutun) * hw, 30 + (i // sutun) * hh
        ims = im if isinstance(im, list) else [im]
        for j, a in enumerate(ims):
            tuval.paste(a, (x + j * KUCUK + (KUCUK - a.width) // 2, y + (KUCUK - a.height) // 2))
        for k, parca in enumerate(etiket.split("\n")[:2]):
            d.text((x + 2, y + KUCUK + 2 + k * 15), parca[:60 if len(ims) > 1 else 30], fill=(0, 0, 0), font=f)
    CIKTI.mkdir(parents=True, exist_ok=True)
    tuval.save(CIKTI / dosya, quality=85)
    print("  →", CIKTI / dosya)


def benzer(env):
    bantlar = [(0, 2), (3, 5), (6, 8), (9, 11), (12, 14), (15, 18)]
    ciftler = {b: [] for b in bantlar}
    grup = defaultdict(list)
    for r in env["resimler"]:
        if "dhash" in r and "kopyasi" not in r:
            grup[r["proje"]].append(r)
    rnd = random.Random(11)
    for rs in grup.values():
        hs = [int(r["dhash"], 16) for r in rs]
        for i in range(len(rs)):
            for j in range(i + 1, len(rs)):
                m = (hs[i] ^ hs[j]).bit_count()
                for b in bantlar:
                    if b[0] <= m <= b[1]:
                        ciftler[b].append((m, rs[i], rs[j]))
    for b, liste in ciftler.items():
        print(f"mesafe {b[0]}-{b[1]}: {len(liste)} çift")
        ornek = rnd.sample(liste, min(16, len(liste)))
        hucre = [([kucuk_resim(a["yol"]), kucuk_resim(c["yol"])],
                  f"d={m}  {a['proje'][:12]}\n{a['ad'][:28]} | {c['ad'][:28]}") for m, a, c in ornek]
        if hucre:
            sayfa(hucre, 4, f"benzer_{b[0]:02d}-{b[1]:02d}.jpg", f"Hamming mesafesi {b[0]}–{b[1]} (rastgele {len(hucre)} çift / {len(liste)})")


def dondurme(env):
    # ham kayıttaki orientation'a bakmak için envanterde w<h dönüşü yeterli değil; ham.jsonl okunur
    import json
    ham = [json.loads(s) for s in open(DATA / "ham.jsonl", encoding="utf-8")]
    adaylar = [k for k in ham if k.get("orient", 1) in (5, 6, 7, 8)]
    print(f"orientation 5-8: {len(adaylar)} resim")
    ornek = random.Random(5).sample(adaylar, min(24, len(adaylar)))
    sayfa([(kucuk_resim(k["yol"]), f"o={k['orient']}\n{os.path.basename(k['yol'])[:28]}") for k in ornek],
          6, "dondurme.jpg", "EXIF döndürme uygulanmış — hepsi dik olmalı")


def klasor(env):
    kl = defaultdict(list)
    for r in env["resimler"]:
        if r["kategori"] != "foto" and "kopyasi" not in r:
            kl[(r["kategori"], r["proje"], r["klasor"])].append(r)
    hucre = []
    for (kat, proje, k), rs in sorted(kl.items()):
        for r in random.Random(1).sample(rs, min(3, len(rs))):
            hucre.append((kucuk_resim(r["yol"]), f"{kat.upper()} ({len(rs)})\n{k.split(os.sep)[-1][:30]}"))
    for i in range(0, len(hucre), 48):
        sayfa(hucre[i:i + 48], 8, f"klasor_{i // 48 + 1:02d}.jpg", "Foto dışı sınıflanan klasörler (klasör başına ≤3 örnek)")


def belge(env):
    kesin_belge, kesin_foto = [], []
    for r in env["resimler"]:
        if "beyaz_oran" not in r or "kopyasi" in r:
            continue
        n = tr_norm(r["klasor"])
        if "ATASMAN" in n:
            kesin_belge.append(r)
        elif any(x in n for x in ("DRONE", "SANTIYE FOTOGRAF", "FOTOGRAFLAR")):
            kesin_foto.append(r)
    print(f"bilinen belge: {len(kesin_belge)} · bilinen foto: {len(kesin_foto)}")
    print(f"{'beyaz≥':>7} {'renk≤':>6} {'belge yakalanan':>16} {'foto yanlış alarm':>18}")
    en_iyi = None
    for bo in (0.3, 0.4, 0.5, 0.6, 0.7):
        for rm in (8, 12, 16, 20):
            yak = sum(r["beyaz_oran"] >= bo and r["renk"] <= rm for r in kesin_belge) / max(1, len(kesin_belge))
            yan = sum(r["beyaz_oran"] >= bo and r["renk"] <= rm for r in kesin_foto)
            print(f"{bo:>7} {rm:>6} {yak:>15.1%} {yan:>12} ({yan / max(1, len(kesin_foto)):.2%})")
            if yan == 0 and (en_iyi is None or yak > en_iyi[2]):
                en_iyi = (bo, rm, yak)
    print("sıfır yanlış alarmla en iyi:", en_iyi)
    # görsel kontrol: eşik 0.5/12'de foto kümesinde alarm verenler
    alarm = [r for r in kesin_foto if r["beyaz_oran"] >= 0.5 and r["renk"] <= 12]
    if alarm:
        sayfa([(kucuk_resim(r["yol"]), f"b={r['beyaz_oran']} r={r['renk']}\n{r['ad'][:28]}")
               for r in random.Random(2).sample(alarm, min(24, len(alarm)))], 6, "belge_yanlis_alarm.jpg",
              "Foto klasöründe olup belge sinyali veren (beyaz≥0.5, renk≤12)")
    sayfa([(kucuk_resim(r["yol"]), f"b={r['beyaz_oran']} r={r['renk']}\n{r['ad'][:28]}")
           for r in random.Random(3).sample(kesin_belge, min(18, len(kesin_belge)))], 6, "belge_ornek.jpg",
          "ATAŞMANLAR klasöründen rastgele")


def buyuk_kirpim(yol: str, boy=KUCUK) -> Image.Image:
    """Büyük önizleme ölçeğinde (uzun kenar 1152) merkezden boy×boy kırpım — pikselleşme ancak böyle görünür."""
    try:
        im = ImageOps.exif_transpose(Image.open(uzun(KAYNAK / yol))).convert("RGB")
        o = 1152 / max(im.size)
        if o < 1:
            im = im.resize((round(im.width * o), round(im.height * o)), Image.LANCZOS)
        x, y = max(0, im.width // 2 - boy // 2), max(0, im.height // 2 - boy // 2)
        return im.crop((x, y, x + boy, y + boy))
    except Exception:
        return Image.new("RGB", (boy, boy), (120, 0, 0))


def keskin(env):
    """keskin_oran bantları: her banttan rastgele resimler, solda küçük resim, sağda büyük ölçekte kırpım."""
    rs = [r for r in env["resimler"] if "keskin_oran" in r and "kopyasi" not in r]
    oranlar = sorted(r["keskin_oran"] for r in rs)
    print(f"{len(rs)} resim · keskin_oran yüzdelikleri:",
          {p: oranlar[int(len(oranlar) * p / 100)] for p in (1, 2, 5, 10, 25, 50)})
    bantlar = [(0, .40), (.40, .45), (.45, .50), (.50, .55), (.55, .60), (.60, .65)]
    for a, b in bantlar:
        bant = [r for r in rs if a <= r["keskin_oran"] < b]
        print(f"oran {a:.2f}–{b:.2f}: {len(bant)} resim")
        ornek = random.Random(7).sample(bant, min(16, len(bant)))
        hucre = [([kucuk_resim(r["yol"]), buyuk_kirpim(r["yol"])],
                  f"o={r['keskin_oran']} k={r['keskin']} {r['w']}x{r['h']}\n{r['proje'][:14]} {r['ad'][:30]}") for r in ornek]
        if hucre:
            sayfa(hucre, 4, f"keskin_{a:.2f}-{b:.2f}.jpg", f"keskin_oran {a:.2f}–{b:.2f} (rastgele {len(hucre)} / {len(bant)})")


def gizlenen(env):
    """'bulanik' bayraklı (paketten gizlenen) resimlerin hepsi, id'leriyle — istisnalar.json 'bulanik_degil' için."""
    rs = sorted((r for r in env["resimler"] if "bulanik" in r["bayrak"]), key=lambda r: r["keskin_oran"])
    print(f"gizlenen bulanık: {len(rs)}")
    for eski in CIKTI.glob("gizlenen_bulanik_*.jpg"):
        eski.unlink()
    hucre = [([kucuk_resim(r["yol"]), buyuk_kirpim(r["yol"])],
              f"{r['id']}  o={r['keskin_oran']}\n{r['proje'][:14]} {r['ad'][:30]}") for r in rs]
    for i in range(0, len(hucre), 32):
        sayfa(hucre[i:i + 32], 4, f"gizlenen_bulanik_{i // 32 + 1:02d}.jpg",
              f"Bulanık/pikselli diye gizlenenler {i + 1}–{min(i + 32, len(hucre))} / {len(hucre)} (sol: resim, sağ: büyük önizleme ölçeğinde kırpım)")


def main():
    env = json_oku(DATA / "envanter.json")
    komut = sys.argv[1] if len(sys.argv) > 1 else "hepsi"
    for ad, fn in (("benzer", benzer), ("dondurme", dondurme), ("klasor", klasor), ("belge", belge), ("keskin", keskin),
                   ("gizlenen", gizlenen)):
        if komut in (ad, "hepsi"):
            print(f"== {ad}")
            fn(env)


if __name__ == "__main__":
    main()
