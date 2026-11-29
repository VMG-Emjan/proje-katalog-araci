"""PDF sayfalarını 4'lü kontak sayfalarına dizer (cikti/_onizleme/sayfa-XX.png) — görsel kontrol için."""
import sys
import pymupdf
import ortak

pdf = sys.argv[1]
adet = int(sys.argv[2]) if len(sys.argv) > 2 else 4
d = pymupdf.open(pdf)
w, h = int(d[0].rect.width), int(d[0].rect.height)
onek = sys.argv[3] if len(sys.argv) > 3 else "sayfa"
for s in range(0, d.page_count, adet):
    out = pymupdf.open()
    pg = out.new_page(width=w * adet, height=h)
    for k in range(adet):
        if s + k < d.page_count:
            pg.show_pdf_page(pymupdf.Rect(k * w, 0, (k + 1) * w, h), d, s + k)
    pg.get_pixmap(dpi=62).save(ortak.CIKTI / "_onizleme" / f"{onek}-{s + 1:02d}.png")
print("tamam")
