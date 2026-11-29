"""Paketin uçtan uca testi (gerçek Edge, headless).

  python arayuz_testi.py --calisma <boş klasör>

Paketi başka bir yola çoğaltır (resimler hardlink) ve oradan file:// ile açar: göreli yollar sınanır.
Senaryo: ad gir → A projesinde 3 seç + kapak + not + İncelendi → B projesinde büyük görünümde
Boşluk/→/Boşluk/K → C projesi Katalogda yok → en büyük projede çizim süresi → Dışa Aktar →
localStorage sil + yenile → İçe Aktar → durum aynı mı. Ekran görüntüleri data/olcum/ui_*.png.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

from ortak import DAGITIM, DATA

HATA = []


def kontrol(kosul, mesaj):
    print(("  ✓ " if kosul else "  ✗ ") + mesaj)
    if not kosul:
        HATA.append(mesaj)


def cogalt(kaynak: Path, hedef: Path):
    if hedef.exists():
        shutil.rmtree(hedef)
    for dp, dn, fn in os.walk(kaynak):
        rel = Path(dp).relative_to(kaynak)
        (hedef / rel).mkdir(parents=True, exist_ok=True)
        for f in fn:
            s, d = Path(dp) / f, hedef / rel / f
            if s.suffix == ".webp":
                os.link(s, d)
            else:
                shutil.copy2(s, d)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--calisma", required=True)
    a = ap.parse_args()
    calisma = Path(a.calisma)
    paket = calisma / "Başka Yer" / "Katalog Seçim"
    cogalt(DAGITIM, paket)
    url = (paket / "index.html").as_uri()
    print("açılıyor:", url)
    goruntu = DATA / "olcum"

    with sync_playwright() as pw:
        tarayici = pw.chromium.launch(channel="msedge", headless=True)
        ctx = tarayici.new_context(viewport={"width": 1440, "height": 900}, accept_downloads=True)
        sayfa = ctx.new_page()
        konsol = []
        sayfa.on("console", lambda m: konsol.append(m.text) if m.type == "error" else None)
        sayfa.on("pageerror", lambda e: konsol.append(str(e)))
        sayfa.on("dialog", lambda d: d.accept())
        sayfa.goto(url)

        kontrol(sayfa.is_visible("#karsilama"), "ilk açılışta karşılama penceresi görünüyor")
        sayfa.fill("#secenAdi", "Test Kişi")
        sayfa.click("#karsilamaTamam")
        kontrol(sayfa.locator(".proje").count() == 104, f"proje listesi 104 satır ({sayfa.locator('.proje').count()})")

        # görünür ilk kareler gerçekten yükleniyor mu
        sayfa.wait_for_timeout(1200)
        yuklu = sayfa.evaluate("""() => [...document.querySelectorAll('.kare img')].slice(0, 12)
            .filter(i => i.complete && i.naturalWidth > 0).length""")
        kontrol(yuklu >= 8, f"ilk kareler yüklendi ({yuklu}/12)")

        # --- A: 3 seç, 2.'yi kapak yap, not, İncelendi
        A = sayfa.get_attribute(".proje[aria-current='true']", "data-kod")
        kareler = sayfa.locator(".kare")
        for i in range(3):
            kareler.nth(i).hover()
            kareler.nth(i).locator(".sec-daire").click()
        kareler.nth(1).hover()
        kareler.nth(1).locator(".kapak-dugme").click()
        sayfa.fill("#projeNotu", "Test notu — drone iyi")
        sayfa.click(".durum-dugme.incelendi")
        kontrol(sayfa.inner_text("#toplamSecili") == "3", f"A ({A}): 3 seçili")
        kontrol(sayfa.locator(".kapak-cerceve.dolu").count() == 1, "A: kapak yuvası dolu")
        sayfa.screenshot(path=str(goruntu / "ui_ana.png"))

        # --- B: büyük görünüm klavye akışı
        sayfa.keyboard.press("Alt+ArrowDown")
        B = sayfa.get_attribute(".proje[aria-current='true']", "data-kod")
        sayfa.locator(".kare").first.click()
        kontrol(sayfa.is_visible("#buyuk"), f"B ({B}): büyük görünüm açıldı")
        sayfa.wait_for_function("document.querySelector('#buyukImg').complete && document.querySelector('#buyukImg').naturalWidth > 0")
        sayfa.keyboard.press("Space")
        sayfa.keyboard.press("ArrowRight")
        sayfa.keyboard.press("Space")
        sayfa.keyboard.press("k")
        sayfa.wait_for_timeout(300)
        sayfa.screenshot(path=str(goruntu / "ui_buyuk.png"))
        sayfa.keyboard.press("Escape")
        kontrol(not sayfa.is_visible("#buyuk"), "Esc büyük görünümü kapattı")
        kontrol(sayfa.inner_text("#toplamSecili") == "5", f"toplam 5 seçili ({sayfa.inner_text('#toplamSecili')})")

        # --- C: katalogda yok
        sayfa.keyboard.press("Alt+ArrowDown")
        C = sayfa.get_attribute(".proje[aria-current='true']", "data-kod")
        sayfa.click(".durum-dugme.yok")
        kontrol(sayfa.inner_text("#incelenenSayi") == "2", "2 proje işaretli (incelendi + katalogda yok)")

        # --- en büyük proje: çizim süresi + katlanmış bölüm
        t = time.time()
        sayfa.click(".proje[data-kod='PX22-0008']")
        sayfa.wait_for_selector(".kare")
        sure = time.time() - t
        n = sayfa.locator(".kare").count()
        kapali = sayfa.locator(".bolum-bas[aria-expanded='false']").count()
        kontrol(sure < 3, f"PX22-0008 çizildi {sure:.2f} sn, {n} kare, {kapali} katlanmış bölüm")
        if kapali:
            t = time.time()
            sayfa.locator(".bolum-bas[aria-expanded='false']").first.click()
            sayfa.wait_for_timeout(100)
            kontrol(time.time() - t < 3, f"katlanmış bölüm açıldı {time.time() - t:.2f} sn, {sayfa.locator('.kare').count()} kare")
        sayfa.click("#gruplama button[data-deger='tarih']")
        sayfa.wait_for_timeout(300)
        sayfa.screenshot(path=str(goruntu / "ui_tarih.png"))
        sayfa.click("#gruplama button[data-deger='klasor']")

        # --- Dışa Aktar
        with sayfa.expect_download() as dl:
            sayfa.click("#disaAktarDugme")
        dosya = calisma / dl.value.suggested_filename
        dl.value.save_as(dosya)
        v = json.loads(dosya.read_text(encoding="utf-8"))
        kontrol(v["ozet"]["secili_resim"] == 5 and v["ozet"]["incelenen"] == 1 and v["ozet"]["katalogda_yok"] == 1,
                f"dışa aktarılan özet {v['ozet']}")
        kontrol(v["secen"] == "Test Kişi" and v["projeler"][A]["not"].startswith("Test notu"), "ad ve not dosyada")
        kontrol(v["projeler"][A]["kapak"] in v["projeler"][A]["secilen"] and v["projeler"][B]["kapak"], "A ve B kapakları dosyada")
        print("   dosya:", dosya.name)

        # --- sıfırla + İçe Aktar
        sayfa.evaluate("localStorage.clear()")
        sayfa.reload()
        if sayfa.is_visible("#karsilama"):
            sayfa.click("#karsilamaTamam")
        kontrol(sayfa.inner_text("#toplamSecili") == "0", "sıfırlandıktan sonra 0 seçili")
        sayfa.set_input_files("#iceAktarDosya", str(dosya))
        sayfa.wait_for_timeout(500)
        kontrol(sayfa.inner_text("#toplamSecili") == "5", f"içe aktarınca 5 seçili ({sayfa.inner_text('#toplamSecili')})")
        kontrol(sayfa.inner_text("#incelenenSayi") == "2", "içe aktarınca 2 proje işaretli")
        sayfa.click(f".proje[data-kod='{A}']")
        kontrol(sayfa.locator(".kapak-cerceve.dolu").count() == 1 and sayfa.input_value("#projeNotu").startswith("Test notu"),
                "A kapağı ve notu geri geldi")

        # --- kalıcılık: yenileyince localStorage'dan gelir
        sayfa.reload()
        kontrol(sayfa.inner_text("#toplamSecili") == "5", "yenileyince seçimler duruyor (localStorage)")

        kontrol(not konsol, f"konsol hatası yok {konsol[:3]}")
        tarayici.close()
    print("SONUÇ:", "GEÇTİ" if not HATA else f"{len(HATA)} HATA")
    return 1 if HATA else 0


if __name__ == "__main__":
    sys.exit(main())
