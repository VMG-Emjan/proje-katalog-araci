"""Pafta konsepti — şematik SVG çizimleri (ölçeksiz). Hiçbiri gerçek bir uygulama çizimi değildir.

Sınıflar (pafta.css): k = kalın (kesilen eleman), o = orta, i = ince, eks = eksen (kesik-nokta), gz = gizli (kesik),
tr = tarama, kr = kırmızı kalem, yz = yazı, bal = balon (harf işareti).
data-ciz="n": DrawSVG ile n. sırada çizilir; data-sol="n": n. sırada opaklıkla belirir (kesikli çizgi / yazı).
"""
import math


def f(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


def d_of(pts, kapali=False):
    s = "M" + " L".join(f"{f(x)},{f(y)}" for x, y in pts)
    return s + (" Z" if kapali else "")


def serit(pts, t):
    """Açık çoklu çizgiyi t kalınlığında kapalı bir sac kesitine çevirir (normal yönünde, miter)."""
    n = len(pts)

    def nrm(a, b):
        dx, dy = b[0] - a[0], b[1] - a[1]
        l = math.hypot(dx, dy) or 1
        return -dy / l, dx / l
    off = []
    for i in range(n):
        if i == 0:
            nx, ny = nrm(pts[0], pts[1]); s = 1
        elif i == n - 1:
            nx, ny = nrm(pts[-2], pts[-1]); s = 1
        else:
            a, b = nrm(pts[i - 1], pts[i]), nrm(pts[i], pts[i + 1])
            mx, my = a[0] + b[0], a[1] + b[1]
            l = math.hypot(mx, my) or 1
            mx, my = mx / l, my / l
            s = min(3, 1 / max(0.2, mx * a[0] + my * a[1]))
            nx, ny = mx, my
        off.append((pts[i][0] + nx * t * s, pts[i][1] + ny * t * s))
    return d_of(pts + off[::-1], True)


def zigzag(p, q, genlik, adim):
    """p→q doğrultusunda yalıtım simgesi (zikzak)."""
    dx, dy = q[0] - p[0], q[1] - p[1]
    l = math.hypot(dx, dy)
    ux, uy = dx / l, dy / l
    nx, ny = -uy, ux
    k = max(2, int(l / adim))
    pts = []
    for i in range(k + 1):
        t = i / k
        s = genlik * (1 if i % 2 else -1)
        pts.append((p[0] + dx * t + nx * s, p[1] + dy * t + ny * s))
    return d_of(pts)


def bulut(cx, cy, rx, ry, n=14):
    """Revizyon bulutu: elips çevresinde dışa dönük yaylar."""
    pts = [(cx + rx * math.cos(2 * math.pi * i / n), cy + ry * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]
    s = f"M{f(pts[0][0])},{f(pts[0][1])}"
    for a, b in zip(pts, pts[1:]):
        r = math.hypot(b[0] - a[0], b[1] - a[1]) * 0.58
        s += f" A{f(r)},{f(r)} 0 0 1 {f(b[0])},{f(b[1])}"
    return s


def bulut_kutu(x, y, w, h, adim=30):
    """Dikdörtgen revizyon bulutu: kenarlar boyunca dışa dönük yaylar (köşedeki metin de bulutun içinde kalır)."""
    def kenar(p, q):
        n = max(2, round(math.hypot(q[0] - p[0], q[1] - p[1]) / adim))
        return [(p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n) for i in range(1, n + 1)]
    kos = [(x, y), (x + w, y), (x + w, y + h), (x, y + h), (x, y)]
    pts = [kos[0]]
    for a, b in zip(kos, kos[1:]):
        pts += kenar(a, b)
    s = f"M{f(pts[0][0])},{f(pts[0][1])}"
    for a, b in zip(pts, pts[1:]):
        r = math.hypot(b[0] - a[0], b[1] - a[1]) * 0.56
        s += f" A{f(r)},{f(r)} 0 0 1 {f(b[0])},{f(b[1])}"
    return s


def ok_ucu(x, y, aci, boy=9):
    a1, a2 = aci + math.radians(155), aci - math.radians(155)
    return d_of([(x + boy * math.cos(a1), y + boy * math.sin(a1)), (x, y), (x + boy * math.cos(a2), y + boy * math.sin(a2))])


def olcu(x1, x2, y, metin, sira, uz=14):
    """Yatay ölçü çizgisi: eğik uçlar, uzatma çizgileri, sayı yerine nitel yazı."""
    g = [f'<path class="i" data-ciz="{sira}" d="M{f(x1)},{f(y)} L{f(x2)},{f(y)}"/>',
         f'<path class="i" data-ciz="{sira}" d="M{f(x1)},{f(y - uz)} L{f(x1)},{f(y + 6)}"/>',
         f'<path class="i" data-ciz="{sira}" d="M{f(x2)},{f(y - uz)} L{f(x2)},{f(y + 6)}"/>',
         f'<path class="o" data-ciz="{sira}" d="M{f(x1 - 5)},{f(y + 5)} L{f(x1 + 5)},{f(y - 5)}"/>',
         f'<path class="o" data-ciz="{sira}" d="M{f(x2 - 5)},{f(y + 5)} L{f(x2 + 5)},{f(y - 5)}"/>',
         f'<text class="yz olc" data-sol="{sira}" x="{f((x1 + x2) / 2)}" y="{f(y - 7)}" text-anchor="middle">{metin}</text>']
    return "\n".join(g)


def bag(harf, x0, y0, x1, y1, metin, sira, sag=True, uz=60):
    """Bağlantı (leader): nesne noktası → balon + yazı."""
    ex = x1 + (uz if sag else -uz)
    g = [f'<circle class="nokta" data-sol="{sira}" cx="{f(x0)}" cy="{f(y0)}" r="2.6"/>',
         f'<path class="i" data-ciz="{sira}" d="M{f(x0)},{f(y0)} L{f(x1)},{f(y1)} L{f(ex)},{f(y1)}"/>',
         f'<g class="bal" data-sol="{sira}"><circle class="i" cx="{f(x1 + (10 if sag else -10))}" cy="{f(y1)}" r="9"/>'
         f'<text class="yz harf" x="{f(x1 + (10 if sag else -10))}" y="{f(y1 + 3.6)}" text-anchor="middle">{harf}</text></g>',
         f'<text class="yz etiket" data-sol="{sira}" x="{f(ex + (6 if sag else -6))}" y="{f(y1 + 4)}" '
         f'text-anchor="{"start" if sag else "end"}">{metin}</text>']
    return "\n".join(g)


# ---------------------------------------------------------------------------------------------- kapak kesiti A–A
def kapak_kesit():
    E = 0.1842                    # çatı eğimi (şematik)
    def yc(x):                    # aşık üstü eksen çizgisi
        return 236 + abs(600 - x) * E
    g = []
    # 1 eksenler (kesik-nokta, opaklıkla)
    for x, h in ((220, "A"), (980, "B")):
        g.append(f'<path class="eks" data-sol="1" d="M{x},150 L{x},548"/>')
        g.append(f'<g data-sol="1"><circle class="i" cx="{x}" cy="566" r="15"/><text class="yz aks" x="{x}" y="571.5" text-anchor="middle">{h}</text></g>')
    # 2 zemin + toprak taraması
    g.append('<path class="k" data-ciz="2" d="M70,470 L1130,470"/>')
    tar = " ".join(f"M{x},{474} L{x - 12},{486}" for x in range(84, 1130, 16))
    g.append(f'<path class="tr" data-sol="2" d="{tar}"/>')
    # 3 temeller (gizli çizgi)
    for x in (220, 980):
        g.append(f'<path class="gz" data-sol="3" d="M{x - 32},470 L{x - 32},504 L{x + 32},504 L{x + 32},470"/>')
    # 4 kolonlar (çift çizgi)
    for x in (220, 980):
        top = yc(x) + 8
        g.append(f'<path class="k" data-ciz="4" d="M{x - 6},470 L{x - 6},{f(top)}"/>')
        g.append(f'<path class="k" data-ciz="4" d="M{x + 6},470 L{x + 6},{f(top)}"/>')
    # 5 makas (çift çizgi)
    for off in (6, 18):
        g.append(f'<path class="k" data-ciz="5" d="{d_of([(214, yc(214) + off), (600, yc(600) + off), (986, yc(986) + off)])}"/>')
    # 6 aşıklar
    for x in list(range(236, 600, 64)) + list(range(632, 980, 64)):
        y = yc(x)
        g.append(f'<path class="o" data-ciz="6" d="M{x - 5},{f(y + 6)} L{x - 5},{f(y - 4)} L{x + 5},{f(y - 4)} L{x + 5},{f(y + 6)}"/>')
    # 7 cephe panelleri (iki yüz + yalıtım)
    for x0, x1 in ((196, 208), (992, 1004)):
        yt = yc(x0) - 10
        g.append(f'<path class="o" data-ciz="7" d="M{x0},466 L{x0},{f(yt)}"/>')
        g.append(f'<path class="o" data-ciz="7" d="M{x1},466 L{x1},{f(yt + 2)}"/>')
        g.append(f'<path class="tr" data-ciz="9" d="{zigzag(((x0 + x1) / 2, 462), ((x0 + x1) / 2, yt + 8), 4, 7)}"/>')
    # 8 çatı panelleri (alt yüz, üst yüz)
    for off in (-5, -29):
        g.append(f'<path class="o" data-ciz="8" d="{d_of([(186, yc(186) + off), (600, yc(600) + off), (1014, yc(1014) + off)])}"/>')
    g.append(f'<path class="o" data-ciz="8" d="M186,{f(yc(186) - 29)} L186,{f(yc(186) - 5)}"/>')
    g.append(f'<path class="o" data-ciz="8" d="M1014,{f(yc(1014) - 29)} L1014,{f(yc(1014) - 5)}"/>')
    # 9 çatı yalıtımı
    g.append(f'<path class="tr" data-ciz="9" d="{zigzag((192, yc(192) - 17), (596, yc(596) - 17), 8, 9)}"/>')
    g.append(f'<path class="tr" data-ciz="9" d="{zigzag((604, yc(604) - 17), (1008, yc(1008) - 17), 8, 9)}"/>')
    # 10 mahya, oluklar, iniş borusu
    g.append(f'<path class="o" data-ciz="10" d="M572,{f(yc(572) - 31)} L600,{f(yc(600) - 42)} L628,{f(yc(628) - 31)}"/>')
    g.append('<path class="o" data-ciz="10" d="M152,292 L152,318 Q152,324 158,324 L186,324 Q192,324 192,318 L192,300"/>')
    g.append('<path class="o" data-ciz="10" d="M1048,292 L1048,318 Q1048,324 1042,324 L1014,324 Q1008,324 1008,318 L1008,300"/>')
    g.append('<path class="o" data-ciz="10" d="M166,324 L166,452 Q166,462 156,462 L136,462"/>')
    g.append('<path class="o" data-ciz="10" d="M178,324 L178,456 Q178,474 160,474 L136,474"/>')
    # 11 ölçü
    g.append(olcu(220, 980, 530, "AÇIKLIK — PROJEYE GÖRE", 11))
    # 12 bağlantılar
    g.append(bag("a", 600, yc(600) - 40, 650, 150, "MAHYA", 12))
    g.append(bag("b", 820, yc(820) - 29, 860, 198, "ÇATI KAPLAMASI · SANDVİÇ PANEL", 12))
    g.append(bag("c", 1004, 400, 1050, 360, "CEPHE PANELİ", 12))
    g.append(bag("d", 344, yc(344) - 4, 330, 372, "AŞIK", 12))
    g.append(bag("e", 986, 440, 1050, 420, "TAŞIYICI ÇELİK", 12))
    g.append(bag("f", 152, 306, 140, 240, "OLUK", 12, sag=False, uz=34))
    g.append(bag("g", 166, 400, 142, 400, "İNİŞ BORUSU", 12, sag=False, uz=34))
    # kırmızı kalem: oluk halkası (damla indiğinde çizilir)
    g.append('<path class="kr" id="oluk-halka" data-kalem="1" d="M146,300 C140,284 196,278 204,300 C212,322 160,338 146,322 C138,312 142,300 150,296"/>')
    g.append('<text class="yz kr-yazi" data-kalem="1" x="136" y="290" text-anchor="end">suyun yolu</text>')
    # damla yolları (görünmez)
    y0 = yc(520) - 29
    g.append(f'<path id="damla-yol-1" class="yol" d="M520,128 L520,{f(y0 - 6)}"/>')
    g.append(f'<path id="damla-yol-2" class="yol" d="{d_of([(520, y0 - 6), (300, yc(300) - 35), (188, yc(188) - 35), (182, yc(182) - 26)])} Q176,296 172,314"/>')
    g.append('<path id="damla-yol-3" class="yol" d="M172,314 L172,458 Q172,468 158,468 L120,468"/>')
    g.append('<path id="damla" class="damla" transform="translate(172,318)" d="M0,-9 C3,-4 5,-1 5,2 A5,5 0 0 1 -5,2 C-5,-1 -3,-4 0,-9 Z"/>')
    return ('<svg class="cizim kesit" id="kesit-aa" viewBox="4 122 1196 468" role="img" aria-labelledby="kesit-baslik kesit-acik">'
            '<title id="kesit-baslik">Kesit A–A, şematik, ölçeksiz</title>'
            '<desc id="kesit-acik">Çelik taşıyıcılı, sandviç panel çatılı ve cepheli bir yapının şematik enine kesiti: '
            'eksenler, zemin, temeller, kolonlar, makas, aşıklar, cephe ve çatı panelleri, mahya, oluk ve iniş borusu. '
            'Açıklık ölçüsü projeye göre değişir.</desc>' + "\n".join(g) + "</svg>")


# ---------------------------------------------------------------------------------------------- sistem profilleri
def _trapez():
    pts = [(0, 124)]
    for i in range(5):
        x = i * 128
        pts += [(x + 26, 124), (x + 46, 80), (x + 82, 80), (x + 102, 124)]
    pts.append((640, 124))
    return serit(pts, 5)


def _kenet():
    pts = [(0, 140)]
    for x in (120, 320, 520):
        pts += [(x - 6, 140), (x - 6, 82), (x - 2, 76), (x + 6, 76), (x + 6, 140)]
    pts.append((640, 140))
    return serit(pts, 5)


def _sandvic():
    pts = [(0, 84)]
    for i in range(4):
        x = i * 160
        pts += [(x + 60, 84), (x + 70, 66), (x + 90, 66), (x + 100, 84)]
    pts.append((640, 84))
    return d_of(pts + [(640, 150), (0, 150)], True)


def _membran():
    return d_of([(0, 104), (160, 104), (320, 104), (480, 104), (640, 104), (640, 150), (480, 150), (320, 150), (160, 150), (0, 150)], True)


PROFILLER = [
    ("trapez", "D1", "Trapez sac", _trapez),
    ("kenet", "D2", "Kenet", _kenet),
    ("sandvic", "D3", "Sandviç panel", _sandvic),
    ("membran", "D4", "Membran", _membran),
]


def _suslemeler():
    """Duruma bağlı ek çizgiler (yalnız ilgili durumda görünür)."""
    s = {}
    s["trapez"] = "".join(f'<path class="o" d="M{x - 9},130 L{x - 9},158 M{x + 9},130 L{x + 9},158 M{x - 9},130 L{x + 9},130 M{x - 9},158 L{x + 3},158"/>' for x in (128, 384, 512))
    s["kenet"] = ("".join(f'<path class="gz" d="M{x - 16},149 L{x + 16},149 M{x},149 L{x},90"/>' for x in (120, 320, 520))
                  + f'<path class="tr" d="{zigzag((6, 164), (634, 164), 12, 12)}"/>'
                  + '<path class="i" d="M0,190 L640,190"/>')
    s["sandvic"] = ('<path class="i" d="M0,142 L640,142"/>'
                    + f'<path class="tr" d="{zigzag((6, 114), (634, 114), 16, 12)}"/>')
    s["membran"] = ('<path class="o" d="M0,98 L640,98"/>'
                    + f'<path class="tr" d="{zigzag((6, 127), (634, 127), 13, 12)}"/>'
                    + "".join(f'<path class="i" d="M{x},98 L{x},176 M{x - 9},98 L{x + 9},98"/>' for x in (120, 360, 600))
                    + '<path class="i" d="' + d_of([(0, 176)] + [p for i in range(5) for p in ((i * 128 + 26, 176), (i * 128 + 46, 150), (i * 128 + 82, 150), (i * 128 + 102, 176))] + [(640, 176)]) + '"/>')
    return s


def profil_svg(ad, kod, baslik, fn, kucuk=True):
    sus = _suslemeler()[ad]
    return (f'<svg class="cizim profil" viewBox="0 0 640 210" role="img" aria-label="{baslik}: şematik kesit, ölçeksiz">'
            f'<path class="k dolgu" data-ciz="1" d="{fn()}"/>'
            f'<g class="sus" data-sol="2">{sus}</g></svg>')


def profil_sahne():
    ilk = PROFILLER[0]
    govde = [f'<path id="morf" class="k dolgu" d="{ilk[3]()}"/>']
    for ad, kod, b, fn in PROFILLER:
        govde.append(f'<path id="morf-{ad}" class="yol" d="{fn()}"/>')
    sus = _suslemeler()
    for ad, *_ in PROFILLER:
        govde.append(f'<g class="sus" data-durum="{ad}">{sus[ad]}</g>')
    return ('<svg class="cizim profil" id="profil-sahne" viewBox="0 0 640 210" aria-hidden="true">' + "".join(govde) + "</svg>")


# ---------------------------------------------------------------------------------------------- kenet detayı
KENET_ACIK = [(412, 250), (412, 150), (404, 142), (394, 142), (390, 150), (390, 156)]
KENET_KAPALI = [(412, 250), (412, 138), (406, 130), (396, 130), (390, 138), (390, 166), (398, 172), (404, 164), (404, 146)]


def kenet_detay(kimlik="kenet-detay", bulutlu=True, harfler=True):
    g = []
    # 1 taşıyıcı alt yapı: trapez sac
    tp = [(40, 384)] + [p for i in range(6) for p in ((40 + i * 124 + 20, 384), (40 + i * 124 + 38, 348), (40 + i * 124 + 78, 348), (40 + i * 124 + 96, 384))] + [(780, 384)]
    g.append(f'<path class="o" data-ciz="1" d="{serit(tp, 4)}"/>')
    # 2 ısı yalıtımı
    g.append('<path class="o" data-ciz="2" d="M40,346 L780,346 M40,262 L780,262"/>')
    g.append(f'<path class="tr" data-ciz="2" d="{zigzag((46, 304), (774, 304), 34, 22)}"/>')
    # 3 ayırıcı tabaka
    g.append('<path class="i" data-ciz="3" d="M40,256 L780,256"/>')
    # 4 klips + gizli vida
    g.append(f'<path class="k" data-ciz="4" d="M372,256 L372,248 L398,248 L398,176 L402,170 L406,176 L406,248"/>')
    g.append('<path class="gz" data-sol="4" d="M385,256 L385,366"/>')
    # 5 sol pan, sağ pan (kenet kıvrımı ayrı)
    g.append(f'<path class="k" data-ciz="5" d="{serit([(40, 250), (380, 250), (390, 244), (390, 156)], 3)}"/>')
    g.append(f'<g id="{kimlik}-sagpan"><path class="k" data-ciz="5" d="{serit([(780, 250), (420, 250), (412, 244)], -3)}"/>'
             f'<path class="k kenet-kivrim" id="{kimlik}-kivrim" data-ciz="5" d="{serit(KENET_KAPALI, 3)}"/></g>')
    g.append(f'<path class="yol" id="{kimlik}-acik" d="{serit(KENET_ACIK, 3)}"/>')
    g.append(f'<path class="yol" id="{kimlik}-kapali" d="{serit(KENET_KAPALI, 3)}"/>')
    # 6 bağlantılar
    if harfler:
        g.append(bag("a", 400, 132, 470, 70, "KENET HATTI · MAKİNEYLE KAPATILIR", 6))
        g.append(bag("b", 402, 214, 470, 190, "GİZLİ KLİPS · SABİT / HAREKETLİ", 6))
        g.append(bag("c", 250, 250, 250, 196, "METAL KAPLAMA", 6, sag=False))
        g.append(bag("d", 600, 304, 640, 420, "ISI YALITIMI", 6))
        g.append(bag("e", 300, 368, 262, 420, "TAŞIYICI ALT YAPI", 6, sag=False))
    # genleşme oku
    g.append('<g class="genlesme" data-sol="6"><path class="i" d="M560,228 L700,228"/>'
             f'<path class="i" d="{ok_ucu(700, 228, 0)}"/><path class="i" d="{ok_ucu(560, 228, math.pi)}"/>'
             '<text class="yz etiket" x="630" y="220" text-anchor="middle">ISIL GENLEŞME</text></g>')
    if bulutlu:
        g.append(f'<path class="kr" data-kalem="1" d="{bulut(398, 154, 44, 40, 12)}"/>')
        g.append('<g data-kalem="1"><path class="kr ucgen" d="M318,96 L336,66 L354,96 Z"/><text class="yz kr-yazi rev" x="336" y="90" text-anchor="middle">A</text></g>')
    return (f'<svg class="cizim detay" id="{kimlik}" viewBox="0 0 820 440" role="img" aria-labelledby="{kimlik}-b {kimlik}-a">'
            f'<title id="{kimlik}-b">Kenet çatı detayı, şematik, ölçeksiz</title>'
            f'<desc id="{kimlik}-a">Genel bir kenet çatı şeması, katmanlar örnektir: taşıyıcı trapez sac, ısı yalıtımı ve ayırıcı tabaka üzerinde iki metal kaplama panosu. '
            f'Panoların kenarları gizli klipsin üzerinde birleşir ve kenet hattı makineyle kapatılır; yüzeyde vida yoktur.</desc>'
            + "\n".join(g) + "</svg>")


def kenet_plan():
    g = []
    # uzun pan: hareketli klips — kısa pan: sabit klips
    for y, uz, tip in ((40, 700, "hareketli"), (150, 300, "sabit")):
        for j in range(4):
            yy = y + j * 18
            g.append(f'<path class="o" data-ciz="1" d="M40,{yy} L{40 + uz},{yy}"/>')
        g.append(f'<path class="o" data-ciz="1" d="M40,{y} L40,{y + 54} M{40 + uz},{y} L{40 + uz},{y + 54}"/>')
        for x in range(90, 40 + uz, 100):
            for j in range(4):
                yy = y + j * 18
                if tip == "hareketli":
                    g.append(f'<path class="i" data-ciz="2" d="M{x - 7},{yy} L{x + 7},{yy} M{x - 7},{yy - 4} L{x - 7},{yy + 4} M{x + 7},{yy - 4} L{x + 7},{yy + 4}"/>')
                else:
                    g.append(f'<rect class="i dolu" data-sol="2" x="{x - 3}" y="{yy - 3}" width="6" height="6"/>')
    g.append('<text class="yz etiket" data-sol="3" x="40" y="28">UZUN PANO · HAREKETLİ KLİPS</text>')
    g.append('<text class="yz etiket" data-sol="3" x="40" y="138">KISA PANO · SABİT KLİPS</text>')
    return ('<svg class="cizim plan" viewBox="0 0 780 220" role="img" aria-label="Şematik plan: uzun panolarda hareketli, kısa panolarda sabit klips">'
            + "\n".join(g) + "</svg>")


# ---------------------------------------------------------------------------------------------- küçük pafta önizlemeleri
def onizleme(tur):
    cer = ('<rect class="i" x="4" y="4" width="232" height="152"/><rect class="o" x="10" y="10" width="220" height="140"/>'
           '<path class="i" data-ciz="3" d="M150,150 L150,128 L230,128 M150,139 L230,139 M190,128 L190,150"/>')
    ic = {
        "kapak": '<path class="o" data-ciz="1" d="M40,112 L200,112 M58,112 L58,78 L120,62 L182,78 L182,112"/><path class="i" data-ciz="2" d="M52,80 L120,58 L188,80"/><circle class="damla-k" cx="92" cy="50" r="3"/>',
        "sistem": f'<path class="o" data-ciz="1" d="M30,70 L50,70 L58,52 L74,52 L82,70 L110,70 L118,52 L134,52 L142,70 L170,70 L178,52 L194,52 L202,70 L212,70"/><path class="o" data-ciz="2" d="M30,104 L70,104 L70,84 L76,84 L76,104 L130,104 L130,84 L136,84 L136,104 L212,104"/>',
        "hesap": "".join(f'<path class="i" data-ciz="1" d="M30,{y} L212,{y}"/>' for y in range(34, 124, 12)) + '<path class="i" data-ciz="2" d="M96,34 L96,118 M150,34 L150,118"/>',
        "proje": "".join(f'<rect class="i" data-ciz="1" x="{30 + (i % 4) * 46}" y="{30 + (i // 4) * 32}" width="38" height="26"/>' for i in range(8)) + '<path class="i" data-ciz="2" d="M30,100 L212,100 M30,110 L180,110"/>',
        "liste": "".join(f'<path class="i" data-ciz="1" d="M30,{y} L212,{y}"/>' for y in range(30, 122, 9)),
        "kenet": '<path class="o" data-ciz="1" d="M30,100 L110,100 L110,56 L116,50 L122,56 L122,100 L212,100"/><path class="i" data-ciz="2" d="M30,108 L212,108 M30,118 L212,118"/>',
        "hastane": "".join(f'<rect class="i" data-ciz="1" x="{30 + (i % 5) * 36}" y="{30 + (i // 5) * 30}" width="30" height="22"/>' for i in range(10)) + '<path class="o" data-ciz="2" d="M30,108 L100,108 L100,94 L104,90 L108,94 L108,108 L150,108"/>',
        "teklif": "".join(f'<rect class="i" data-ciz="1" x="30" y="{y}" width="180" height="12"/>' for y in (30, 48, 66, 84)) + '<rect class="o" data-ciz="2" x="30" y="104" width="60" height="14"/>',
        "bos": '<path class="kr" d="M30,30 L212,120 M212,30 L30,120"/>',
    }[tur]
    return f'<svg class="cizim onizleme" viewBox="0 0 240 160" aria-hidden="true">{cer}{ic}</svg>'
