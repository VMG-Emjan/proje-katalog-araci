"""veri/katalog.json'u üretir: firma bilgisi, rakamlar, sayımlar ve referans listesi.
Kaynaklar: firma.json (WEB, web sitesi proje künyeleri) + eski katalogdaki referans tablosu (K15).
Editoryal metinler icerik.py'dedir; bu betik yalnız kaynak veriyi taşır ve biçimler.
"""
import re

import pymupdf

import ortak


def tr_baslik(s):
    """BÜYÜK HARFLİ kaynak metni Türkçe başlık biçimine çevirir (kısaltmalar korunur)."""
    kisaltma = {"PVC", "TPO", "FPO", "PUR", "PIR", "AVM", "HES", "GES", "OSB", "A.Ş", "A.Ş.", "TİC.", "SAN."}
    kelimeler = []
    for k in s.split():
        if k.upper() in kisaltma:
            kelimeler.append(k)
            continue
        if k.upper() in ("VE", "İLE"):
            kelimeler.append(k.replace("İ", "i").lower())
            continue
        ilk, kalan = k[0], k[1:]
        kalan = kalan.replace("I", "ı").replace("İ", "i").lower()
        kelimeler.append(ilk + kalan)
    sonuc = " ".join(kelimeler).replace(" - ", " – ")
    return ELLE_DUZELTME.get(sonuc, sonuc)


# kaynaktaki bitişik yazım / kısaltma hataları (veri/metin_notlari.md'ye işlendi)
ELLE_DUZELTME = {   # örnek
    "Tedarikçi A – Proje A Üretim Tes.": "Tedarikçi A – Proje A Üretim Tesisi",
}


def eski_referanslar():
    d = pymupdf.open(str(ortak.ESKI_KATALOG))
    satirlar = []
    for sn in (39, 40):
        for tablo in d[sn].find_tables().tables:
            for r in tablo.extract():
                r = [c.replace("\n", " ").strip() for c in r if c and c.strip()]   # düzensiz sütunlar: boşları at
                if len(r) < 5 or not re.fullmatch(r"20\d\d", r[0]):
                    continue
                yil, il, ad, kapsam, miktar = r[:5]
                satirlar.append({
                    "ad": tr_baslik(ad), "isveren": "", "il": tr_baslik(il), "yil": int(yil),
                    "kapsam": tr_baslik(kapsam),
                    "m2": miktar.replace("M²", "").replace("M2", "").strip(), "kaynak": "K15", "gizli": False,
                })
    return satirlar


def t23_listesi():
    """T23 s.5–8 'Projelerimizden bazıları' tabloları. Sütun sınırları kelime x konumundan (pt):
    il < 125 ≤ müşteri-proje < 385 ≤ kapsam < 735 ≤ miktar. İl'i boş satırlar önceki satırın devamıdır."""
    d = pymupdf.open(str(ortak.TANITIM_2023))
    satirlar = []
    for sn in (4, 5, 6, 7):
        kelimeler = [w for w in d[sn].get_text("words") if 150 < w[1] < 560]
        hatlar = {}
        for w in kelimeler:
            hatlar.setdefault(round(w[1] / 4), []).append(w)
        for y in sorted(hatlar):
            s = {"il": [], "ad": [], "kapsam": [], "m2": []}
            for w in sorted(hatlar[y], key=lambda w: w[0]):
                s["il" if w[0] < 125 else "ad" if w[0] < 385 else "kapsam" if w[0] < 735 else "m2"].append(w[4])
            s = {k: " ".join(v).strip() for k, v in s.items()}
            if s["il"] and s["ad"]:
                s["sayfa"] = sn + 1
                satirlar.append(s)
            elif satirlar and (s["ad"] or s["kapsam"]):          # devam satırı
                for k in ("ad", "kapsam", "m2"):
                    if s[k]:
                        satirlar[-1][k] = (satirlar[-1][k] + " " + s[k]).strip()
    for s in satirlar:
        s["m2"] = s["m2"].replace("M²", "").strip().strip("-").strip()
        s["kapsam"] = re.sub(r"\s*\+\s*", " + ", s["kapsam"]).strip(" +")
        for k in ("il", "ad", "kapsam"):
            s[k] = tr_baslik(s[k])
    return satirlar


T23_DUZELTME = [  # (aranan, yerine) — örnek yazım düzeltmeleri
    ("Dolğulu", "Dolgulu"), ("Poliüretran", "Poliüretan"), ("Sant.", "Santrali"), ("Sist.", "Sistemi"),
]
T23_KAYMA_BASLANGICI = "Örnek Kayıt"   # kaynak tabloda bu satırdan itibaren kapsam sütunu kaymışsa, kayıtlar bir sonraki sütundan okunur


def t23_temiz():
    sonuc = []
    for s in t23_listesi():
        if s["sayfa"] == 8 and (sonuc and sonuc[-1].get("kayma") or T23_KAYMA_BASLANGICI in s["ad"]):
            s["kayma"] = True
            sonuc.append(s)
            continue
        for k in ("ad", "kapsam"):
            for a, b in T23_DUZELTME:
                s[k] = s[k].replace(a, b)
        s["ad"] = s["ad"].strip("“”\" ")
        sonuc.append(s)
    return [s for s in sonuc if not s.get("kayma")]


def web_referanslar(firma_verisi):
    satirlar = []
    for p in firma_verisi["projeler"]:
        m2 = next((f'{int(m["sayi"]):,}'.replace(",", ".") for m in p.get("metraj_sayi") or []
                   if m["birim"] == "m²" and not m["belirsiz"]), "")
        il = p["iller"][0] if p.get("iller") else (p.get("ulke") or "")
        satirlar.append({"ad": p["ad"], "isveren": p["isveren"] or "", "il": il, "yil": p["yil"],
                         "kapsam": p.get("kapsam") or "", "m2": m2, "kaynak": "WEB", "gizli": p.get("gizli", False)})
    return satirlar


def hazirla():
    firma_verisi = ortak.oku_json(ortak.FIRMA_JSON)
    web = web_referanslar(firma_verisi)
    eski = eski_referanslar()
    web.sort(key=lambda r: (-(r["yil"] or 0), r["ad"]))
    eski.sort(key=lambda r: (-r["yil"], r["ad"]))
    s = firma_verisi["sayimlar"]
    veri = {
        "firma": firma_verisi["firma"],
        "rakamlar": [{"deger": r["deger"], "ek": r["ek"], "etiket": r["etiket"]} for r in firma_verisi["rakamlar"]],
        "sayimlar": {"kayit": s["kayit"], "il_sayisi": s["il_sayisi"], "isveren_sayisi": s["isveren_sayisi"],
                     "yil_en_eski": s["yil_en_eski"], "yil_en_yeni": s["yil_en_yeni"],
                     "ile_gore": s["ile_gore"], "yila_gore": s["yila_gore"]},
        "referanslar": web,
        "eski_referanslar": eski,
        "t23_liste": t23_temiz(),
        "kaynak": {"WEB": str(ortak.FIRMA_JSON), "K15": str(ortak.ESKI_KATALOG)},
    }
    ortak.yaz_json(ortak.VERI / "katalog.json", veri)
    print(f"WEB {len(web)} kayıt, K15 {len(eski)} kayıt → {ortak.VERI / 'katalog.json'}")
    return veri


if __name__ == "__main__":
    v = hazirla()
    for r in v["eski_referanslar"][:4] + v["referanslar"][:4]:
        print(r)
