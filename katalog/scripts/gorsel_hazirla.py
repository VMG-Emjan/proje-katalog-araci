"""veri/gorsel_secimi.json'daki her görseli orijinalinden okuyup gorseller/ altına dijital kalitede yazar
ve veri/gorsel_listesi.csv'ye kaynağıyla birlikte kaydeder.

Seçim kaydı biçimi:  "anahtar": {"id": "<envanter id>"}                      → Projeler klasöründeki orijinal
                     "anahtar": {"dosya": "<Çalışma'ya göre yol>"}              → Ürün Görselleri vb. doğrudan dosya
                     "anahtar": {"pdf": "tanitim|katalog", "sayfa": n, "xref": x} → PDF'ten çıkarım (yedek)
Uzun kenar 2400 px, JPEG q80, EXIF temizlenir. 1600 px altı kaynaklar REVİZE olarak işaretlenir.
"""
import csv
import io
import sys

import pillow_heif
import pymupdf
from PIL import Image, ImageOps

import ortak

pillow_heif.register_heif_opener()
UZUN_KENAR = 2400
REVIZE_SINIRI = 1600


def boyut(anahtar):
    """Dijital PDF için uzun kenar: tam genişlik görseller 1900 px, diğerleri 1200 px (A4'te ~150+ dpi)."""
    if anahtar == "proje/kapak-dron":                 # katalog kapağı, baskı (revize 2026-11-12)
        return 3600
    if anahtar.startswith("proje/kapak") or anahtar == "genel/hakkimizda":   # hakkımızda: büyük kullanılıyor (2026-11-25)
        return 2400
    if anahtar.startswith("tanitim/"):                  # yatay tanıtım: ana görsel 1600, küçükler 900
        return 1500 if anahtar.endswith("-1") else 820
    if anahtar.startswith("proje/") and anahtar.endswith("-1") or anahtar.startswith("genel/rakamlar"):
        return 1900
    return 1200


def pdf_gorsel(kaynak, sayfa, xref):
    yol = {"tanitim": ortak.TANITIM_2023_HQ, "katalog": str(ortak.ESKI_KATALOG)}[kaynak]
    d = pymupdf.open(yol)
    pix = pymupdf.Pixmap(d, xref)
    if pix.n - pix.alpha > 3:
        pix = pymupdf.Pixmap(pymupdf.csRGB, pix)
    return Image.open(io.BytesIO(pix.tobytes("png"))), f"{yol} s.{sayfa} xref {xref}"


def ac(kayit):
    env = ortak.envanter()
    if "id" in kayit:
        r = env[kayit["id"]]
        return Image.open(ortak.kaynak_yol(r)), str(ortak.kaynak_yol(r)), r["proje"].split(" ")[0]
    if "dosya" in kayit:
        yol = ortak.CALISMA / kayit["dosya"]
        return Image.open(yol), str(yol), ""
    im, kaynak = pdf_gorsel(kayit["pdf"], kayit["sayfa"], kayit["xref"])
    return im, kaynak, ""


def hazirla(sadece=None, secim_adi="gorsel_secimi.json", liste_adi="gorsel_listesi.csv"):
    secim = ortak.oku_json(ortak.VERI / secim_adi)
    liste_yolu = ortak.VERI / liste_adi
    eski = {}
    if liste_yolu.exists():
        with open(liste_yolu, encoding="utf-8-sig", newline="") as f:
            eski = {r["anahtar"]: r for r in csv.DictReader(f, delimiter=";")}
    satirlar = dict(eski)
    for anahtar, kayit in secim.items():
        if anahtar.startswith("_") or (sadece and anahtar not in sadece):
            continue
        hedef = ortak.GORSEL / f"{anahtar}.jpg"
        if hedef.exists() and anahtar in eski and not sadece and "--hepsi" not in sys.argv:
            continue
        im, kaynak, kod = ac(kayit)
        im = ImageOps.exif_transpose(im).convert("RGB")
        w0, h0 = im.size
        if "kirp" in kayit:                        # [sol, üst, sağ, alt] oransal
            l, t, r, b = kayit["kirp"]
            im = im.crop((int(l * w0), int(t * h0), int(r * w0), int(b * h0)))
        boy = boyut(anahtar)
        im.thumbnail((boy, boy), Image.LANCZOS)
        hedef.parent.mkdir(parents=True, exist_ok=True)
        im.save(hedef, "JPEG", quality=70, optimize=True, progressive=True)
        satirlar[anahtar] = {
            "anahtar": anahtar, "proje": kod, "kaynak": kaynak,
            "kaynak_boyut": f"{w0}x{h0}", "cikti_boyut": f"{im.size[0]}x{im.size[1]}",
            "durum": "REVİZE" if max(w0, h0) < REVIZE_SINIRI or "pdf" in kayit else "",
            "not": kayit.get("not", ""),
        }
        print(anahtar, satirlar[anahtar]["cikti_boyut"], satirlar[anahtar]["durum"])
    with open(liste_yolu, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["anahtar", "proje", "kaynak", "kaynak_boyut", "cikti_boyut", "durum", "not"], delimiter=";")
        w.writeheader()
        w.writerows(satirlar[k] for k in sorted(satirlar))


ISO_BELGELERI = [("iso-9001", "ISO 9001.2015.pdf"), ("iso-14001", "ISO 14001.2015.pdf"),
                 ("iso-45001", "ISO 45001.2018.pdf"), ("iso-10002", "ISO 10002.2018.pdf")]


def belgeler():
    """ISO belgelerinin ilk sayfasını küçük görsel olarak gorseller/belge/ altına yazar."""
    klasor = ortak.KURUMSAL + "Belgeler" + chr(92) + "ISO" + chr(92)
    (ortak.GORSEL / "belge").mkdir(parents=True, exist_ok=True)
    for ad, dosya in ISO_BELGELERI:
        s = pymupdf.open(klasor + dosya)[0]
        pix = s.get_pixmap(matrix=pymupdf.Matrix(900 / s.rect.width, 900 / s.rect.width))
        im = Image.open(io.BytesIO(pix.tobytes("png"))).convert("RGB")
        im.save(ortak.GORSEL / "belge" / f"{ad}.jpg", "JPEG", quality=78, optimize=True)
        print(ad, im.size)


if __name__ == "__main__":
    if "--belge" in sys.argv:
        belgeler()
    else:
        if "--tanitim" in sys.argv:
            hazirla(None, "tanitim_gorsel_secimi.json", "tanitim_gorsel_listesi.csv")
        else:
            hazirla(set(a for a in sys.argv[1:] if not a.startswith("--")) or None)
