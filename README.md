# Proje Katalog Aracı

> 🇹🇷 **Türkçe sürüm:** Bu projenin Türkçe belgeli hâli [Releases → Türkçe sürüm](https://github.com/VMG-Emjan/cad-proje-katalogu/releases/tag/turkce) altında. *(A Turkish-language edition is available under Releases.)*

A two-part toolkit written to produce a corporate catalog and a company presentation file from a construction firm's project photo archive.

## 1. Catalog Selection Desk (`scripts/` + `arayuz/`)

Scans thousands of photos in project folders, measures their quality and packages an offline selection screen.

| Stage | Script | What it does |
|---|---|---|
| 1 | `envanter.py` | Reads each image once: SHA-256, dimensions, EXIF, dHash, sharpness, document signal → `data/envanter.json` |
| 2 | `olcum.py` | Contact sheets and numeric measurements for visually verifying thresholds |
| 3 | `onizleme.py` | WebP previews for the grid and large view (cached) |
| 4 | `paketle.py` | `arayuz/` + `veri.js` + previews → a distributable package that opens via `file://` |
| 6 | `secim_topla.py` | Collects the selected originals from the selection file, renaming them, and verifies them with SHA-256 |
| - | `kaynak_anlik.py` | Snapshot / comparison proving that the source folder was not touched |
| - | `arayuz_testi.py` | End-to-end test of the package in a real browser (headless Edge, Playwright) |

## 2. Catalog / presentation generator (`katalog/`)

Generates HTML pages with Python, converts them to PDF with headless Chromium and checks the PDF automatically.

- `scripts/uret.py` → portrait A4 corporate catalog (`cikti/katalog.html`)
- `scripts/tanitim_uret.py` → landscape A4 presentation file (`cikti/tanitim.html`)
- `scripts/pdf_al.py` → HTML → PDF (Playwright), bookmarks, image compression, PNG preview
- `scripts/kontrol.py` → checks whether every m² value in the PDF exists in the source, missing images, links
- `scripts/cizimler.py`, `cizimler_ek.py` → schematic (not to scale) roof / facade sections, drawn in code as SVG
- `scripts/alt_bilgi.py` → SVG of the footer line that turns into a logo mark in the middle
- `sablon/` → catalog, page and theme CSS

## About the data

This repository contains **code only**. Real company data, project lists, photos, logos, backups and internal notes have been removed.

- All companies, projects, employers, locations and figures in `katalog/scripts/icerik.py`, `tanitim_icerik.py`, `proje_birlik.py`, `referans_duzelt.py` and `final_siralama.py`
  are **fictitious sample data** ("Örnek Yapı", "Tedarikçi A", "Proje A", "Şehir 1").
- Logo files are not in the repository; put your own logo under `katalog/gorseller/logo/`.
- Small, **fictitious** data files have been added so that the code can be run with sample data:
  `ornek-veri/veri/firma.json`, `katalog/veri/katalog.json`,
  `data/siniflama_kurallari.json`, `data/istisnalar.json`, `data/proje_kodlari.json`.
  `cd katalog && python scripts/uret.py` and `python scripts/tanitim_uret.py` generate HTML with these samples (photos appear empty, without placeholders).
- Real photo folders are not in the repository; paths are provided via environment variables (see `.env.example`).

## Requirements

Python 3.11+, `pillow`, `pillow-heif`, `pymupdf`, `playwright`, `segno`, `openpyxl`.

```
pip install pillow pillow-heif pymupdf playwright segno openpyxl
python -m playwright install chromium
```
