"""Seçim yardımı: bir projenin en iyi adaylarını numaralı kontak sayfasına dizer (cikti/_kontak/<kod>.jpg).
Kullanım: python kontak.py PX19-0005 [adet]   |   python kontak.py KAPAK
"""
import sys
from PIL import Image, ImageDraw, ImageOps
import pillow_heif

import ortak

pillow_heif.register_heif_opener()
HUCRE = (360, 240)


def kucuk(yol):
    im = Image.open(yol)
    im.draft("RGB", (HUCRE[0] * 2, HUCRE[1] * 2))
    im = ImageOps.exif_transpose(im).convert("RGB")
    im.thumbnail(HUCRE)
    return im


def sayfa(ad, kayitlar, sutun=6):
    satir = (len(kayitlar) + sutun - 1) // sutun
    tuval = Image.new("RGB", (sutun * HUCRE[0], satir * (HUCRE[1] + 22)), "white")
    ciz = ImageDraw.Draw(tuval)
    for i, (etiket, yol) in enumerate(kayitlar):
        x, y = (i % sutun) * HUCRE[0], (i // sutun) * (HUCRE[1] + 22)
        try:
            tuval.paste(kucuk(yol), (x, y))
        except Exception as e:                          # okunamayan dosya kontak sayfasını durdurmasın
            ciz.text((x + 8, y + 8), f"HATA {e}"[:60], fill="red")
        ciz.text((x + 4, y + HUCRE[1] + 4), f"{i + 1:02d} {etiket}"[:58], fill="black")
    hedef = ortak.CIKTI / "_kontak" / f"{ad}.jpg"
    hedef.parent.mkdir(parents=True, exist_ok=True)
    tuval.save(hedef, quality=80)
    print(hedef)


if __name__ == "__main__":
    kod = sys.argv[1]
    adet = int(sys.argv[2]) if len(sys.argv) > 2 else 24
    env = ortak.envanter()
    if kod.startswith("URUN:"):                       # URUN:14 → Ürün Görselleri\14 ...\Kendi Fotoğraflarımız
        klasor = next(ortak.URUN_GORSELLERI.glob(kod[5:] + " *")) / "Kendi Fotoğraflarımız"
        dosyalar = sorted(p for p in klasor.iterdir() if p.suffix.lower() in (".jpg", ".jpeg", ".png", ".heic", ".webp"))[:adet]
        kay = [(p.name, p) for p in dosyalar]
        kod = "URUN-" + kod[5:]
    elif kod == "KAPAK":
        kay = [(f"{k} {env[i]['w']}x{env[i]['h']}", ortak.kaynak_yol(env[i])) for k, i in sorted(ortak.kapaklar().items())]
    else:
        kay = [(f"{r['id']} {r['w']}x{r['h']} p{ortak.puan(r)}", ortak.kaynak_yol(r)) for r in ortak.adaylar(kod)[:adet]]
    sayfa(kod, kay)
