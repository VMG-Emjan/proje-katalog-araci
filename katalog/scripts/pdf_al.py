"""HTML → PDF (headless Chromium, Playwright) + PNG önizleme.
Kullanım: python pdf_al.py cikti/ornek.html [cikti/Katalog 2026.pdf] [--png]
"""
import sys
from pathlib import Path

import pymupdf
from playwright.sync_api import sync_playwright

import ortak

CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"


def pdf_al(html_yolu, pdf_yolu):
    with sync_playwright() as p:
        tarayici = p.chromium.launch(executable_path=CHROME)
        s = tarayici.new_page()
        s.goto(Path(html_yolu).resolve().as_uri(), wait_until="networkidle")
        s.evaluate("document.fonts.ready")
        # (revize 2026-11-11, baskı) dikey katalogdaki çizim etiketleri ölçeğe göre 3–5 pt'ye düşüyordu: her çizimin ekrandaki
        # ölçeğine göre etiketler en az ~6 pt olacak şekilde büyütülür. Daire içindeki harfler (.harf) hariç; arka kapak çizimi de dahil (2026-11-12).
        s.evaluate("""() => { const HEDEF = 8.0;   // CSS px ≈ 6 pt (Calibri font-size-adjust ile ~6,4 pt)
            for (const svg of document.querySelectorAll('.sayfa svg.cizim')) {
                const vb = svg.viewBox.baseVal; if (!vb || !vb.width) continue;
                const k = svg.getBoundingClientRect().width / vb.width;
                for (const t of svg.querySelectorAll('text:not(.harf)')) {
                    const fs = parseFloat(getComputedStyle(t).fontSize);
                    if (fs * k < HEDEF) { t.style.fontSize = (HEDEF / k) + 'px'; t.style.letterSpacing = '.02em'; }
                }
            } }""")
        tasma = s.evaluate("""() => [...document.querySelectorAll('.sayfa *')]
            .filter(el => el.scrollHeight > el.clientHeight + 2 && getComputedStyle(el).overflow !== 'visible' && el.tagName !== 'FIGURE')
            .map(el => (el.closest('.sayfa').id || '?') + ' > ' + el.tagName.toLowerCase() + '.' + el.className)""")
        for t in tasma:
            print("TAŞMA:", t)
        s.pdf(path=str(pdf_yolu), prefer_css_page_size=True, print_background=True)
        tarayici.close()


def yer_imleri():
    """cikti/sayfa_haritasi.json + icerik.py → PDF yer imleri [seviye, başlık, sayfa]."""
    import icerik
    harita = ortak.oku_json(ortak.CIKTI / "sayfa_haritasi.json")
    B, S, P = icerik.BOLUMLER, icerik.SISTEMLER, icerik.PROJELER
    t = [[1, "Kapak", 1], [1, "İçindekiler", harita["icindekiler"]], [1, f'{B["kurumsal"][0]} {B["kurumsal"][1]}', harita["hakkimizda"]],
         [2, "Hakkımızda", harita["hakkimizda"]], [2, "Rakamlarla Örnek Yapı", harita["rakamlar"]], [2, "Hizmet alanlarımız", harita["hizmetler"]],
         [1, f'{B["muhendislik"][0]} {B["muhendislik"][1]}', harita["muhendislik"]],
         [2, "Danışmanlık ve shop drawing", harita["muhendislik"]], [2, "Sac işleme merkezi", harita["sac-isleme"]]]
    for bolum in ("cati", "cephe", "yalitim"):
        sis = [k for k in icerik.SISTEM_SIRASI if S[k]["bolum"] == bolum]
        t.append([1, f"{B[bolum][0]} {B[bolum][1]}", harita[f"s-{sis[0]}"]])
        t += [[2, S[k]["baslik"], harita[f"s-{k}"]] for k in sis]
    import uret
    gruplar = uret.proje_gruplari()
    t.append([1, f'{B["projeler"][0]} {B["projeler"][1]}', harita[f"p-{gruplar[0][0]}"]])
    t += [[2, P[k]["baslik"], harita[f"p-{k}"]] for g in gruplar for k in g]
    t += [[1, f'{B["referanslar"][0]} {B["referanslar"][1]}', harita["referanslar-1"]],
          [1, f'{B["belgeler"][0]} {B["belgeler"][1]}', harita["belgeler"]], [1, "İletişim", harita["arka-kapak"]]]
    return t


def tanitim_yer_imleri():
    import tanitim_icerik
    h = ortak.oku_json(ortak.CIKTI / "tanitim_sayfa_haritasi.json")
    no, P = h["no"], {p["slug"]: p for p in tanitim_icerik.PROJELER}
    t = [[1, "Kapak", 1], [1, "01 Kurumsal", no["hakkimizda"]], [2, "Hakkımızda", no["hakkimizda"]],
         [2, "Faaliyet alanlarımız", no["faaliyet"]], [1, "02 Organizasyon", no["yonetim"]],
         [2, "Yönetim şeması", no["yonetim"]], [2, "Şantiye yönetim şeması", no["santiye"]],
         [1, "03 Proje listesi", no["liste-1"]], [1, "04 Projelerimiz", no[f"p-{h['projeler'][0]}"]]]
    t += [[2, P[s]["baslik"], no[f"p-{s}"]] for s in h["projeler"]]
    t += [[1, "05 Tedarikçiler ve belgeler", no["tedarikciler"]], [2, "Tedarikçilerimiz", no["tedarikciler"]],
          [2, "Belgelerimiz", no["belgeler"]], [1, "İletişim", no["arka-kapak"]]]
    return t


def son_islem(pdf_yolu, metaveri=None, tur="katalog"):
    d = pymupdf.open(pdf_yolu)
    if metaveri:
        d.set_metadata({**d.metadata, **metaveri})
    if tur == "tanitim":
        # katalogdan paylaşılan büyük görseller küçük kutularda da kullanılıyor: ekranda 150 dpi yeterli
        orj = pymupdf.open(stream=Path(pdf_yolu).read_bytes(), filetype="pdf")   # bellekte: dosya kilitlenmesin
        d.rewrite_images(dpi_threshold=190, dpi_target=150, quality=72)
        # rewrite_images kapaktaki karartma geçişinin (CSS gradient → PDF Pattern) kaynağını bozuyor: kapak özgün hâliyle geri konur
        d.delete_page(0)
        d.insert_pdf(orj, from_page=0, to_page=0, start_at=0)
        orj.close()
        d.set_toc(tanitim_yer_imleri())
    elif (ortak.CIKTI / "sayfa_haritasi.json").exists() and d.page_count > 10:
        d.set_toc(yer_imleri())
    gecici = Path(str(pdf_yolu) + ".tmp")
    d.save(gecici, garbage=4, deflate=True, clean=True)
    d.close()
    gecici.replace(pdf_yolu)


def png(pdf_yolu, dpi=70):
    d = pymupdf.open(pdf_yolu)
    klasor = ortak.CIKTI / "_onizleme"
    klasor.mkdir(exist_ok=True)
    for i, s in enumerate(d):
        s.get_pixmap(dpi=dpi).save(klasor / f"{Path(pdf_yolu).stem}-{i + 1:02d}.png")
    print(f"{d.page_count} sayfa, {Path(pdf_yolu).stat().st_size / 1e6:.1f} MB → {klasor}")


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    html_yolu = Path(args[0])
    pdf_yolu = Path(args[1]) if len(args) > 1 else html_yolu.with_suffix(".pdf")
    pdf_al(html_yolu, pdf_yolu)
    tur = "tanitim" if html_yolu.stem == "tanitim" else "katalog"
    baslik = "Örnek Yapı — Tanıtım Dosyası" if tur == "tanitim" else "Örnek Yapı — Kurumsal Katalog"
    son_islem(pdf_yolu, {"title": baslik, "author": "Örnek Yapı", "subject": "Çatı ve cephe sistemleri"}, tur)
    if "--png" in sys.argv:
        png(pdf_yolu)
