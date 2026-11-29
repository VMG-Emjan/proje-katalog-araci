# Proje Katalog Aracı

Bir yapı firmasının proje fotoğraf arşivinden kurumsal katalog ve tanıtım dosyası üretmek için yazılmış iki parçalı araç seti.

## 1. Katalog Seçim Masası (`scripts/` + `arayuz/`)

Proje klasörlerindeki binlerce fotoğrafı tarar, kalite ölçer ve çevrimdışı çalışan bir seçim ekranı paketler.

| Aşama | Betik | Ne yapar |
|---|---|---|
| 1 | `envanter.py` | Her resmi bir kez okur: SHA-256, ölçü, EXIF, dHash, keskinlik, belge sinyali → `data/envanter.json` |
| 2 | `olcum.py` | Eşikleri gözle doğrulamak için temas sayfaları ve sayısal ölçümler |
| 3 | `onizleme.py` | Izgara ve büyük görünüm için WebP önizlemeler (önbellekli) |
| 4 | `paketle.py` | `arayuz/` + `veri.js` + önizlemeler → dağıtılabilir, `file://` ile açılan paket |
| 6 | `secim_topla.py` | Seçim dosyasından seçilen orijinalleri adlandırarak toplar ve SHA-256 ile doğrular |
| - | `kaynak_anlik.py` | Kaynak klasöre dokunulmadığını kanıtlayan anlık görüntü / karşılaştırma |
| - | `arayuz_testi.py` | Paketin gerçek tarayıcıda (headless Edge, Playwright) uçtan uca testi |

## 2. Katalog / tanıtım üreticisi (`katalog/`)

Python ile HTML sayfaları üretir, headless Chromium ile PDF'e çevirir ve PDF'i otomatik denetler.

- `scripts/uret.py` → dikey A4 kurumsal katalog (`cikti/katalog.html`)
- `scripts/tanitim_uret.py` → yatay A4 tanıtım dosyası (`cikti/tanitim.html`)
- `scripts/pdf_al.py` → HTML → PDF (Playwright), yer imleri, görsel sıkıştırma, PNG önizleme
- `scripts/kontrol.py` → PDF'teki her m² değerinin kaynakta olup olmadığı, eksik görseller, bağlantılar
- `scripts/cizimler.py`, `cizimler_ek.py` → şematik (ölçeksiz) çatı / cephe kesitleri, SVG olarak kod ile çizilir
- `scripts/alt_bilgi.py` → sayfa altı çizgisinin ortada logo işaretine dönüşen SVG'si
- `sablon/` → katalog, sayfa ve tema CSS'leri

## Veri hakkında

Bu depo **yalnız kodu** içerir. Gerçek firma verisi, proje listeleri, fotoğraflar, logolar, yedekler ve iç notlar çıkarılmıştır.

- `katalog/scripts/icerik.py`, `tanitim_icerik.py`, `proje_birlik.py`, `referans_duzelt.py` ve `final_siralama.py` içindeki
  firma, proje, işveren, yer ve rakamların tamamı **uydurma örnek veridir** ("Örnek Yapı", "Tedarikçi A", "Proje A", "Şehir 1").
- Logo dosyaları depoda yoktur; `katalog/gorseller/logo/` altına kendi logonuzu koyun.
- Kodun örnek verilerle açılabilmesi için küçük, **uydurma** veri dosyaları eklenmiştir:
  `ornek-veri/veri/firma.json`, `katalog/veri/katalog.json`,
  `data/siniflama_kurallari.json`, `data/istisnalar.json`, `data/proje_kodlari.json`.
  `cd katalog && python scripts/uret.py` ve `python scripts/tanitim_uret.py` bu örneklerle HTML üretir (fotoğraflar yer tutucusuz, boş görünür).
- Gerçek fotoğraf klasörleri depoda yoktur; yollar ortam değişkenleriyle verilir (bkz. `.env.example`).

## Gereksinimler

Python 3.11+, `pillow`, `pillow-heif`, `pymupdf`, `playwright`, `segno`, `openpyxl`.

```
pip install pillow pillow-heif pymupdf playwright segno openpyxl
python -m playwright install chromium
```
