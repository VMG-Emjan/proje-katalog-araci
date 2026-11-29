"""Aşama 4 — Dağıtım paketi: Dağıtım\\Katalog Seçim\\ (index.html + veri.js + img\\k, img\\b + ÖNCE OKU.txt).

  python paketle.py
Önbellekte eksik önizleme varsa paket üretilmez (yarım paket gönderilmesin).
Resimler _onbellek'ten sabit bağlantı (hardlink) ile konur; olmazsa kopyalanır.
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import sys
from datetime import date
from pathlib import Path

from ortak import DAGITIM, DATA, KOK, ONBELLEK, json_oku
from onizleme import VARSAYILAN, klasor_adlari

ARAYUZ = KOK / "arayuz"
KAT_KISA = {"foto": "f", "belge": "b", "sorun": "s", "lojistik": "l"}

ONCE_OKU = """KATALOG SEÇİM MASASI — ÖNCE OKUYUN
====================================

Bu klasörde {proje} projenin {resim} fotoğrafı var. Kataloğa girecek fotoğrafları
buradan seçeceksiniz. İnternet ya da kurulum gerekmez.

AÇMAK
  1. Klasör bir .zip içinde geldiyse ÖNCE zip'i bir klasöre çıkarın
     (sağ tık → Tümünü ayıkla). Zip'in içinden açarsanız fotoğraflar görünmez.
  2. "index.html" dosyasına çift tıklayın. Chrome ya da Edge ile açılır.
  3. Klasörün içindeki dosyaları taşımayın, silmeyin, adlarını değiştirmeyin.

SEÇMEK
  - Solda projeler yıllara göre sıralı. Bir projeye tıklayın.
  - Fotoğrafın sol üstündeki daire: seç / bırak.
  - Sağ üstteki yıldız: o projenin kapak fotoğrafı (her projede bir tane).
  - Fotoğrafa tıklayınca büyür. Büyük görünümde:
      ← →     önceki / sonraki
      Boşluk  seç / bırak
      K       kapak yap
      Esc     kapat
  - "+2 benzer" yazan fotoğrafın neredeyse aynı kopyaları var; tıklayınca açılır.
  - "Kusur/şikayet klasörü", "Belge/ataşman klasörü" etiketli fotoğraflar o tür
    klasörlerden geliyor; kataloğa uygun olup olmadığına siz karar verin.
  - Bir projeyi bitirince üstteki "İncelendi"ye basın. Katalogda olmayacak projeye
    "Katalogda yok" deyin. Soldaki ilerleme çubuğu dolar.

KAYDETMEK VE GERİ GÖNDERMEK
  - Seçimler bu bilgisayarda, bu tarayıcıda otomatik saklanır; pencereyi kapatıp
    sonra devam edebilirsiniz.
  - Tarayıcı geçmişi/verisi temizlenirse seçimler silinir. Bu yüzden ara ara
    sağ üstteki "Dışa Aktar"a basın: İndirilenler klasörüne
    "secimler_<adınız>_<tarih>.json" adlı küçük bir dosya iner.
  - BİTİRİNCE: son "Dışa Aktar" dosyasını geri gönderin. Başka bir yerde devam
    etmek için "İçe Aktar" ile o dosyayı yükleyin.

Paket: {paket}
"""


def gorunur_resimler(env):
    return [r for r in env["resimler"]
            if "kopyasi" not in r and "bozuk" not in r["bayrak"] and "bulanik" not in r["bayrak"]]


def paket_ozeti(env) -> str:
    """Paketin içerik parmak izi (tarihsiz). Seçim dosyası hangi içeriğe ait, onu eşlemek için."""
    return hashlib.sha256("\n".join(sorted(f"{r['proje']}|{r['id']}" for r in gorunur_resimler(env))).encode()).hexdigest()[:6]


def main():
    env = json_oku(DATA / "envanter.json")
    kk, bk = klasor_adlari(VARSAYILAN)
    gorunur = gorunur_resimler(env)

    eksik = [r["id"] for r in gorunur
             if not (ONBELLEK / kk / f"{r['id']}.webp").exists() or not (ONBELLEK / bk / f"{r['id']}.webp").exists()]
    if eksik:
        print(f"DUR: {len(eksik)} resmin önizlemesi yok (önce onizleme.py). Örnek: {eksik[:5]}")
        return 2

    paket = f"{date.today().isoformat()}-{paket_ozeti(env)}"

    kod = {p["klasor"]: p["kod"] for p in env["projeler"]}
    resimler = {p["kod"]: [] for p in env["projeler"]}
    for r in gorunur:  # envanter zaten proje + tarih sırasında
        k = {"i": r["id"], "w": r["w"], "h": r["h"], "k": r["klasor"], "a": r["ad"], "c": KAT_KISA[r["kategori"]]}
        if r.get("tarih"):
            k["t"], k["ts"] = r["tarih"], r["tarih_kaynak"]
        if r.get("benzeri"):
            k["b"] = r["benzeri"]
        if r.get("benzer_sayisi"):
            k["n"] = r["benzer_sayisi"]
        if "dusuk_cozunurluk" in r["bayrak"]:
            k["q"] = 1
        if r.get("diger_projeler"):
            k["d"] = r["diger_projeler"]
        resimler[kod[r["proje"]]].append(k)
    projeler = [{"kod": p["kod"], "ad": p["ad"], "klasor": p["klasor"], "yil": p["yil"],
                 "n": len(resimler[p["kod"]])} for p in env["projeler"]]
    # proje kodu tekil olmalı (arayüz kodla anahtarlıyor)
    assert len({p["kod"] for p in projeler}) == len(projeler), "aynı proje kodu iki klasörde"

    hedef = DAGITIM
    assert KOK in hedef.parents, hedef
    if hedef.exists():
        shutil.rmtree(hedef)
    (hedef / "img" / "k").mkdir(parents=True)
    (hedef / "img" / "b").mkdir(parents=True)

    for ad in ("index.html", "style.css", "app.js"):
        shutil.copy2(ARAYUZ / ad, hedef / ad)
    veri = {"paket": paket, "olusturma": env["olusturma"], "toplam": len(gorunur),
            "projeler": projeler, "resimler": resimler}
    (hedef / "veri.js").write_text(
        "window.KATALOG = " + json.dumps(veri, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")
    (hedef / "ÖNCE OKU.txt").write_text(
        ONCE_OKU.format(proje=len(projeler), resim=f"{len(gorunur):,}".replace(",", "."), paket=paket),
        encoding="utf-8-sig")

    bag = kopya = 0
    for r in {r["id"]: r for r in gorunur}.values():
        for kaynak, alt in ((ONBELLEK / kk, "k"), (ONBELLEK / bk, "b")):
            s, d = kaynak / f"{r['id']}.webp", hedef / "img" / alt / f"{r['id']}.webp"
            try:
                os.link(s, d)
                bag += 1
            except OSError:
                shutil.copy2(s, d)
                kopya += 1

    # doğrulama: veri.js'teki her id için iki dosya da var mı
    idler = {k["i"] for liste in resimler.values() for k in liste}
    yok = [i for i in idler if not (hedef / "img" / "k" / f"{i}.webp").exists()
           or not (hedef / "img" / "b" / f"{i}.webp").exists()]
    boyut = sum(f.stat().st_size for f in hedef.rglob("*") if f.is_file())
    print(f"paket {paket}: {len(projeler)} proje, {len(gorunur)} resim kaydı, {len(idler)} tekil önizleme")
    print(f"  resim dosyası: {bag} bağlantı, {kopya} kopya · eksik: {len(yok)}")
    print(f"  veri.js {(hedef / 'veri.js').stat().st_size / 2**20:.1f} MB · paket toplam {boyut / 2**20:.0f} MB")
    print(f"  → {hedef}")
    return 1 if yok else 0


if __name__ == "__main__":
    sys.exit(main())
