"""Katalog PDF'i için otomatik denetim.
1) Olgu: PDF'teki her 'N m²' değeri kaynak veride (icerik.py, katalog.json, firma.json rakamları) bulunmalı.
2) Görseller: HTML'in başvurduğu her dosya diskte olmalı; REVİZE bayraklı görseller listelenir.
3) PDF: sayfa sayısı, boyut, yer imleri, iç ve dış bağlantılar.
Kullanım: python kontrol.py "cikti/Katalog 2026.pdf"
"""
import csv
import re
import sys
from pathlib import Path

import pymupdf

import icerik
import ortak

SAYI_M2 = re.compile(r"(\d{1,3}(?:\.\d{3})+|\d{2,4})\s*m²")
KATALOG_KODU = re.compile(r"\b[A-ZÇŞ]{1,2}-\d{2}\b|(?i:\bpafta\w*)")


def kaynak_sayilari():
    s = set()
    import tanitim_icerik
    kaynak_metin = Path(icerik.__file__).read_text(encoding="utf-8") + Path(tanitim_icerik.__file__).read_text(encoding="utf-8")
    s |= set(re.findall(r"\d{1,3}(?:\.\d{3})+|\d{2,4}", kaynak_metin))
    v = ortak.oku_json(ortak.VERI / "katalog.json")
    for r in v["referanslar"] + v["eski_referanslar"] + v.get("t23_liste", []):
        if r["m2"]:
            s.add(r["m2"])
    for r in v["rakamlar"]:
        s.add(f'{r["deger"]:,}'.replace(",", "."))
    # proje_birlik: sunucu belgelerinden ve tanıtım künyelerinden gelen m² değerleri (2026-11-13)
    import proje_birlik as PB
    _pb = {v[0] for v in PB.ALAN.values()} | {y["m2"] for y in PB.YENI}
    return (s) | _pb


def main(pdf_yolu, html_adi="katalog.html", liste_adi="gorsel_listesi.csv"):
    hatalar = 0
    d = pymupdf.open(pdf_yolu)
    kaynak = kaynak_sayilari()
    print(f"PDF: {pdf_yolu}\n  {d.page_count} sayfa · {Path(pdf_yolu).stat().st_size / 1e6:.1f} MB · {len(d.get_toc())} yer imi")

    # 1) olgu denetimi
    kaynaksiz = []
    for i, s in enumerate(d):
        for m in SAYI_M2.findall(s.get_text()):
            if m not in kaynak:
                kaynaksiz.append((i + 1, m))
    print(f"  m² değerleri: kaynaksız {len(kaynaksiz)}" + (f" → {kaynaksiz}" if kaynaksiz else ""))
    hatalar += len(kaynaksiz)

    # 1b) katalog kodu / pafta kalıntısı (2026-10 tasarım kuralı: S-01, P-01, K-01… ve pafta anteti sayfada gösterilmez)
    kod = [(i + 1, m) for i, s in enumerate(d) for m in KATALOG_KODU.findall(s.get_text())]
    print(f"  katalog kodu / pafta kalıntısı: {len(kod)}" + (f" → {kod}" if kod else ""))
    hatalar += len(kod)

    # 2) görseller
    html = (ortak.CIKTI / html_adi).read_text(encoding="utf-8")
    yollar = set(re.findall(r'src="\.\./([^"]+)"', html))
    eksik = [y for y in yollar if not (ortak.KOK / y).exists()]
    print(f"  görsel başvurusu: {len(yollar)} · eksik {len(eksik)}" + (f" → {eksik}" if eksik else ""))
    hatalar += len(eksik)
    revize = []
    for ad in {liste_adi, "gorsel_listesi.csv"}:
        with open(ortak.VERI / ad, encoding="utf-8-sig") as f:
            revize += [r for r in csv.DictReader(f, delimiter=";") if r["durum"] and f'gorseller/{r["anahtar"]}.jpg' in yollar]
    pdften = [r for r in revize if ".pdf" in r["kaynak"].lower()]
    print(f"  REVİZE: {len(revize)} görsel ({len(pdften)} tanesi eski PDF'ten alındı; orijinali bulunursa değiştirilmeli)")
    for r in revize:
        if ".pdf" not in r["kaynak"].lower() or len(revize) < 6:
            print(f"    {r['anahtar']} ({r['kaynak_boyut']}) — {r['not']}")

    # 3) bağlantılar
    ic, dis = 0, set()
    for s in d:
        for l in s.get_links():
            if l.get("uri"):
                dis.add(l["uri"])
            elif l.get("nameddest") or l.get("page", -1) >= 0:
                ic += 1
    print(f"  iç bağlantı {ic} · dış bağlantı {sorted(dis)}")
    print("SONUÇ:", "TEMİZ" if not hatalar else f"{hatalar} sorun")
    return hatalar


if __name__ == "__main__":
    tanitim = "Tanıtım" in sys.argv[1] or "tanitim" in sys.argv[1].lower()
    sys.exit(1 if main(sys.argv[1], *(("tanitim.html", "tanitim_gorsel_listesi.csv") if tanitim else ())) else 0)
