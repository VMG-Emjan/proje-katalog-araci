"""FİNAL seçimindeki projeleri uygulama alanına göre büyükten küçüğe sıralayıp seçim tablosu (xlsx) üretir.
Alan yalnız doğrulanmış künyeden gelir (ALAN sözlüğü; kaynak sütunu dosyada görünür). Eşleşmeyenler en alta düşer.
Çıktı: cikti/FİNAL projeler - alana göre.xlsx
"""
import csv
import re

from openpyxl import Workbook
from openpyxl.comments import Comment
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

import ortak

# kod → (alan m², künye adı, işveren, kaynak)
ALAN = {   # UYDURMA ÖRNEK VERİ
    "PX22-0001": (12000, "Proje A Üretim Tesisi", "Tedarikçi A", "örnek künye"),
    "PX24-0002": (8500, "Proje B Depo Binası", "Tedarikçi B", "örnek künye"),
    "PX21-0003": (5000, "Proje C", "Tedarikçi C", "örnek künye"),
}


def klasor_bul():
    return {d.split(" ")[0]: d for d in (p.name for p in ortak.PROJELER.iterdir() if p.is_dir())}


def kullanilanlar():
    """Katalog veya tanıtımda görseli kullanılan proje kodları."""
    kod = set()
    for ad in ("gorsel_listesi.csv", "tanitim_gorsel_listesi.csv"):
        with open(ortak.VERI / ad, encoding="utf-8-sig") as f:
            for r in csv.DictReader(f, delimiter=";"):
                m = re.search(r"\b(E(?:M|S)?\d{2}-\d{2,4})\b", r["proje"] + " " + r["not"] + " " + r["kaynak"])
                if m:
                    kod.add(m.group(1))
    return kod


def satirlar():
    env = ortak.envanter()
    final = ortak.final_secim()
    kapak = ortak.kapaklar()
    klasor = klasor_bul()
    kullan = kullanilanlar()
    s = []
    for kod, p in final.items():
        ids = [i for i in p["secilen"] if i in env]
        if not ids:
            continue
        rs = [env[i] for i in ids]
        drone = sum(1 for r in rs if ortak.drone_mu(r) or re.search(r"DRON", r["yol"].upper()))
        buyuk = sum(1 for r in rs if max(r["w"], r["h"]) >= 3000 and "bulanik" not in r["bayrak"])
        enbuyuk = max(rs, key=lambda r: r["w"] * r["h"])
        alan, kunye, isveren, kaynak = ALAN.get(kod, (None, "", "", ""))
        s.append({
            "kod": kod, "klasor_ad": p["ad"], "kunye": kunye, "isveren": isveren, "alan": alan, "kaynak": kaynak,
            "foto": len(ids), "buyuk": buyuk, "drone": drone, "cozunurluk": f'{enbuyuk["w"]}×{enbuyuk["h"]}',
            "kapak": "var" if kod in kapak else "", "kullanildi": "evet" if kod in kullan else "",
            "yol": str(ortak.PROJELER / klasor[kod]) if kod in klasor else "",
        })
    s.sort(key=lambda r: (r["alan"] is None, -(r["alan"] or 0), r["kod"]))
    return s


def yaz(s):
    wb = Workbook()
    ws = wb.active
    ws.title = "FİNAL projeler"
    F = "Arial"
    ince = Side(style="thin", color="D3CFC6")
    baslik_dolgu = PatternFill("solid", fgColor="141414")
    sec_dolgu = PatternFill("solid", fgColor="FFFF00")
    alansiz_dolgu = PatternFill("solid", fgColor="F2F0EB")

    ws["A1"] = "Örnek Yapı — FİNAL seçimindeki projeler, uygulama alanına göre (büyükten küçüğe)"
    ws["A1"].font = Font(name=F, bold=True, size=13)
    ws["A2"] = ("Seçmek istediğiniz projelerin 'Seç' hücresine (sarı) x yazın. Alan yalnız doğrulanmış künyeden alındı "
                "(kaynak sütunu); alanı bilinmeyen projeler tablonun sonunda, gri zeminlidir.")
    ws["A2"].font = Font(name=F, size=9, italic=True, color="6B6A65")
    ws["A3"], ws["A4"], ws["A5"] = "Seçilen proje", "Seçilen toplam alan (m²)", "Seçilenlerin FİNAL fotoğrafı"
    for c in ("A3", "A4", "A5"):
        ws[c].font = Font(name=F, size=9, bold=True)

    bas = ["Sıra", "Seç", "Kod", "Klasör adı", "Künye adı", "İşveren", "Alan (m²)", "Alan kaynağı", "FİNAL foto",
           "≥3000 px", "Drone", "En büyük çözünürlük", "KAPAK GENEL", "Katalog/Tanıtımda", "Klasör yolu"]
    ilk = 7
    for j, b in enumerate(bas, 1):
        c = ws.cell(ilk, j, b)
        c.font = Font(name=F, bold=True, color="FFFFFF", size=9)
        c.fill = baslik_dolgu
        c.alignment = Alignment(vertical="center", wrap_text=True)
    for i, r in enumerate(s):
        n = ilk + 1 + i
        deger = [i + 1, "", r["kod"], r["klasor_ad"], r["kunye"], r["isveren"], r["alan"], r["kaynak"], r["foto"],
                 r["buyuk"], r["drone"], r["cozunurluk"], r["kapak"], r["kullanildi"], r["yol"]]
        for j, v in enumerate(deger, 1):
            c = ws.cell(n, j, v)
            c.font = Font(name=F, size=9)
            c.border = Border(bottom=ince)
            c.alignment = Alignment(vertical="top")
            if r["alan"] is None:
                c.fill = alansiz_dolgu
        ws.cell(n, 2).fill = sec_dolgu
        ws.cell(n, 2).alignment = Alignment(horizontal="center")
        ws.cell(n, 7).number_format = "#,##0"
        if r["yol"]:
            ws.cell(n, 15).hyperlink = r["yol"]
            ws.cell(n, 15).font = Font(name=F, size=9, color="0000FF", underline="single")
    son = ilk + len(s)
    ws["B3"] = f'=COUNTIF(B{ilk + 1}:B{son},"x")'
    ws["B4"] = f'=SUMIF(B{ilk + 1}:B{son},"x",G{ilk + 1}:G{son})'
    ws["B5"] = f'=SUMIF(B{ilk + 1}:B{son},"x",I{ilk + 1}:I{son})'
    ws["B4"].number_format = "#,##0"
    for c in ("B3", "B4", "B5"):
        ws[c].font = Font(name=F, size=9, bold=True)
    dv = DataValidation(type="list", formula1='"x"', allow_blank=True)
    ws.add_data_validation(dv)
    dv.add(f"B{ilk + 1}:B{son}")
    ws.cell(ilk, 11).comment = Comment("Drone: EXIF kamera modeli (DJI / Hasselblad L1D) veya klasör adında 'Drone' geçen FİNAL fotoğrafları. "
                                       "Meta verisi silinmiş havadan çekimler sayılmaz.", "Katalog")
    ws.cell(ilk, 8).comment = Comment("T23 = eski tanıtım dosyası · WEB = firma web sitesi proje künyeleri (firma.json).", "Katalog")
    genislik = [5, 5, 10, 34, 34, 22, 11, 26, 9, 8, 7, 13, 11, 11, 70]
    for j, w in enumerate(genislik, 1):
        ws.column_dimensions[get_column_letter(j)].width = w
    ws.freeze_panes = f"D{ilk + 1}"
    ws.auto_filter.ref = f"A{ilk}:O{son}"
    hedef = ortak.CIKTI / "FİNAL projeler - alana göre.xlsx"
    wb.save(hedef)
    return hedef


if __name__ == "__main__":
    s = satirlar()
    print(yaz(s), len(s), "proje,", sum(1 for r in s if r["alan"]), "alanlı")
    for r in s[:12]:
        print(r["kod"], r["alan"], r["kunye"], r["foto"], r["drone"])
