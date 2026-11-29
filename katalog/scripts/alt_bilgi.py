"""Sayfa altı: iki yatay çizgi (üst kırmızı, alt koyu gri) sayfanın tam ortasında örnek logo işaretinin iki şeridine dönüşüp yoluna devam eder.
İnce çizgi logoya yaklaşırken şerit kalınlığına çıkar ve kesintisiz renkli logoya bağlanır (2026-10, deneme varyantı D seçildi).
Alt çizgi, eski tek çizginin (.antet üst kenarı) hizasındadır; svg .antet içine konur.
Not: işaret geometrisi örnek (genel bir çatı şevronu) olup herhangi bir firmanın logosu değildir.
"""

MUREKKEP = "#0E0E0E"
# renkli işaret: üst şerit kırmızı, alt şerit koyu gri; eğik yüzler bir ton koyu, çatı altı açık gri
KIRMIZI, KIRMIZI_K = "#4A5A6A", "#3A4754"
GRI, SIYAH = "#6B7280", "#1F2937"
ZEMIN = "#E5E7EB"
EN = 297 - 2 * 14          # .antet genişliği (mm): yatay tanıtım 297 - 2×14; dikey katalog 210 - 2×14 = 182
EN_DIKEY = 210 - 2 * 14
LOGO_ORTA_X = 132.0        # işaretin simetri ekseni (logo birimi)
LOGO_Y = (2.0, 140.0)      # işaretin üst / alt sınırı (logo birimi)

# işaretin 10 parçası (logo birimi)
UST = [  # üst şerit: sol kanat, sol eğik, tepe, sağ eğik, sağ kanat
    [(24.0, 46.0), (64.0, 46.0), (58.0, 72.0), (18.0, 72.0)],
    [(64.0, 46.0), (110.0, 2.0), (108.0, 26.0), (58.0, 72.0)],
    [(108.0, 26.0), (110.0, 2.0), (154.0, 2.0), (156.0, 26.0)],
    [(156.0, 26.0), (154.0, 2.0), (200.0, 46.0), (206.0, 72.0)],
    [(246.0, 72.0), (240.0, 46.0), (200.0, 46.0), (206.0, 72.0)],
]
ALT = [  # alt şerit
    [(8.0, 106.0), (52.0, 106.0), (46.0, 140.0), (2.0, 140.0)],
    [(52.0, 106.0), (106.0, 56.0), (104.0, 86.0), (46.0, 140.0)],
    [(104.0, 86.0), (106.0, 56.0), (158.0, 56.0), (160.0, 86.0)],
    [(160.0, 86.0), (158.0, 56.0), (212.0, 106.0), (218.0, 140.0)],
    [(262.0, 140.0), (256.0, 106.0), (212.0, 106.0), (218.0, 140.0)],
]
# her şeridin tek parça dış hattı (parçalar ayrı çizilince aralarında kılcal boşluk görünüyor)
UST_HAT = [(24.0, 46.0), (64.0, 46.0), (110.0, 2.0), (154.0, 2.0), (200.0, 46.0), (240.0, 46.0), (246.0, 72.0),
           (206.0, 72.0), (156.0, 26.0), (108.0, 26.0), (58.0, 72.0), (18.0, 72.0)]
ALT_HAT = [(8.0, 106.0), (52.0, 106.0), (106.0, 56.0), (158.0, 56.0), (212.0, 106.0), (256.0, 106.0), (262.0, 140.0),
           (218.0, 140.0), (160.0, 86.0), (104.0, 86.0), (46.0, 140.0), (2.0, 140.0)]


class Cizim:
    """Logo birimini mm'ye çevirir. `taban`: logodaki hangi y, alt çizginin (eski üst çizgi hizası) y'sine denk gelir."""

    def __init__(self, yukseklik_mm, taban, en=EN):
        self.en, self.orta = en, en / 2
        self.s = yukseklik_mm / (LOGO_Y[1] - LOGO_Y[0])
        self.ust_bosluk = (taban - LOGO_Y[0]) * self.s + 0.6   # svg'nin alt çizgi üstünde kalan yüksekliği
        self.taban = taban

    def p(self, x, y):
        return (round(self.orta + (x - LOGO_ORTA_X) * self.s, 3), round(self.ust_bosluk + (y - self.taban) * self.s, 3))

    def y(self, y):
        return self.p(0, y)[1]

    def poligon(self, noktalar, renk=MUREKKEP):
        d = " ".join(f"{x},{y}" for x, y in (self.p(*n) for n in noktalar))
        return f'<polygon points="{d}" fill="{renk}"/>'

    def cizgi(self, x1, y1, x2, y2, kalinlik, renk=MUREKKEP):
        return (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{renk}" stroke-width="{kalinlik}"/>')

    def svg(self, icerik, alt_tasma=3.0):
        h = self.ust_bosluk + alt_tasma
        return (f'<svg class="alt-cizgi" viewBox="0 0 {self.en} {h:.3f}" style="height:{h:.3f}mm;bottom:calc(100% - {alt_tasma}mm)" '
                f'xmlns="http://www.w3.org/2000/svg">{icerik}</svg>')


def renkli_logo(c):
    """İşaret renkleri. Şerit önce tek parça (eğik yüz rengi) çizilir, düz yüzler üstüne: parçalar arasında kılcal boşluk kalmaz."""
    zemin = [[(46.0, 46.0), (218.0, 46.0), (218.0, 72.0), (46.0, 72.0)],
             [(46.0, 106.0), (218.0, 106.0), (218.0, 140.0), (46.0, 140.0)]]
    return ("".join(c.poligon(z, ZEMIN) for z in zemin)
            + c.poligon(UST_HAT, KIRMIZI_K) + "".join(c.poligon(UST[i], KIRMIZI) for i in (0, 2, 4))
            + c.poligon(ALT_HAT, SIYAH) + "".join(c.poligon(ALT[i], GRI) for i in (0, 2, 4)))


def kalinlasan(yukseklik, kalinlik=0.2, boy=22, en=EN):
    """İnce çizgi, logoya yaklaşırken şerit kalınlığına kadar kalınlaşıp logoya dönüşür (taban hizalı)."""
    c = Cizim(yukseklik, 140.0, en)
    parca = [renkli_logo(c)]
    for taban, ust, (sol_alt, sol_ust), (sag_alt, sag_ust), renk in ((72.0, 46.0, (18.0, 24.0), (246.0, 240.0), KIRMIZI),
                                                                      (140.0, 106.0, (2.0, 8.0), (262.0, 256.0), GRI)):
        yt, yu = c.y(taban), c.y(ust)
        # kama, kanadın içine .15 mm girer: birleşimde kılcal çizgi kalmasın
        xa, xu = c.p(sol_alt, 0)[0], c.p(sol_ust, 0)[0]
        parca.append(f'<polygon points="0,{yt} 0,{yt - kalinlik} {xa - boy},{yt - kalinlik} {xu + .15},{yu} {xa + .15},{yt}" fill="{renk}"/>')
        xa, xu = c.p(sag_alt, 0)[0], c.p(sag_ust, 0)[0]
        parca.append(f'<polygon points="{en},{yt} {en},{yt - kalinlik} {xa + boy},{yt - kalinlik} {xu - .15},{yu} {xa - .15},{yt}" fill="{renk}"/>')
    return c.svg("".join(parca))


def antet_svg(en=EN):
    return kalinlasan(5, en=en)
