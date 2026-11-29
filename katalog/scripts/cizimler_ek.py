"""Katalog için ek şematik kesitler (ölçeksiz). cizimler.py'nin yardımcılarını ve sınıf adlarını kullanır:
k kalın · o orta · i ince · tr tarama · gz gizli · eks eksen · kr kırmızı · dolgu açık dolgu · yz yazı.
Hiçbiri uygulama çizimi değildir; sistemin katmanlarını anlatır.
"""
import math

from cizimler import bag, d_of, f, olcu, ok_ucu, serit, zigzag


def _svg(kimlik, vb, baslik, g):
    return (f'<svg class="cizim" id="{kimlik}" viewBox="{vb}" role="img" aria-label="{baslik}: şematik, ölçeksiz">'
            + "\n".join(g) + "</svg>")


def _trapez_pts(x0, x1, y, h=34, adim=110):
    pts = [(x0, y)]
    x = x0
    while x + adim <= x1:
        pts += [(x + 18, y), (x + 34, y - h), (x + 70, y - h), (x + 86, y)]
        x += adim
    pts.append((x1, y))
    return pts


def _toprak(x0, x1, y, adim=16):
    return f'<path class="tr" d="{" ".join(f"M{x},{y + 4} L{x - 12},{y + 16}" for x in range(x0 + 14, x1, adim))}"/>'


def _ok(x0, y0, x1, y1, sinif="i"):
    aci = math.atan2(y1 - y0, x1 - x0)
    return f'<path class="{sinif}" d="M{f(x0)},{f(y0)} L{f(x1)},{f(y1)}"/><path class="{sinif}" d="{ok_ucu(x1, y1, aci, 10)}"/>'


# ---------------------------------------------------------------------------------------------- sandviç panel (tek panel kesiti)
def sandvic_panel():
    g = []
    ust = [(40, 150)]
    for i in range(4):
        x = 40 + i * 200
        ust += [(x + 70, 150), (x + 82, 118), (x + 118, 118), (x + 130, 150)]
    ust.append((860, 150))
    g.append(f'<path class="k" d="{serit(ust, 4)}"/>')
    g.append('<path class="k" d="M40,236 L860,236"/>')
    g.append(f'<path class="tr" d="{zigzag((46, 194), (854, 194), 34, 20)}"/>')
    g.append('<path class="o" d="M40,150 L40,236 M860,150 L860,236"/>')
    g.append(olcu(40, 860, 290, "MODÜLER GENİŞLİK · ÜRETİCİYE GÖRE", 1))
    g.append(bag("a", 300, 118, 330, 56, "ÜST SAC · BOYALI GALVANİZ / ALÜMİNYUM", 1))
    g.append(bag("b", 560, 194, 560, 84, "YALITIM · PUR / PIR / TAŞYÜNÜ", 1, uz=30))
    g.append(bag("c", 160, 236, 130, 270, "ALT SAC", 1, sag=False, uz=40))
    return _svg("c-sandvic", "0 20 960 300", "Sandviç panel kesiti", g)


# ---------------------------------------------------------------------------------------------- membranlı sandviç (kombi) panel
def kombi_panel():
    g = []
    # iki panel yan yana, üstte fabrikada kaplı membran + bindirme şeridi
    for x0, x1 in ((40, 452), (448, 860)):
        g.append(f'<path class="k" d="M{x0},136 L{x1},136 M{x0},232 L{x1},232 M{x0},136 L{x0},232 M{x1},136 L{x1},232"/>')
        g.append(f'<path class="tr" d="{zigzag((x0 + 6, 184), (x1 - 6, 184), 38, 20)}"/>')
    g.append('<path class="kr" d="M40,128 L470,128"/>')
    g.append('<path class="kr" d="M430,122 L860,122"/>')
    g.append('<path class="gz" d="M430,128 L470,128"/>')
    # taşıyıcı aşık
    g.append('<path class="o" d="M230,232 L230,262 L270,262 L270,232 M610,232 L610,262 L650,262 L650,232"/>')
    g.append('<path class="gz" d="M250,128 L250,262 M630,128 L630,262"/>')
    g.append(olcu(430, 470, 90, "BİNDİRME", 1, uz=10))
    g.append(bag("a", 700, 122, 600, 60, "MEMBRAN · FABRİKADA KAPLI", 1, uz=30))
    g.append(bag("b", 160, 184, 120, 290, "YALITIM ÇEKİRDEĞİ", 1, sag=False, uz=40))
    g.append(bag("c", 250, 200, 330, 290, "GİZLİ BAĞLANTI", 1, uz=40))
    g.append(bag("d", 650, 250, 700, 290, "AŞIK", 1, uz=30))
    return _svg("c-kombi", "0 40 900 270", "Membranlı sandviç panel kesiti", g)


# ---------------------------------------------------------------------------------------------- sentetik membran çatı
def membran_cati():
    g = []
    tp = _trapez_pts(40, 860, 250, 40, 110)
    g.append(f'<path class="o" d="{serit(tp, 4)}"/>')
    g.append('<path class="i" d="M40,206 L860,206"/>')                      # buhar dengeleyici
    g.append('<path class="o" d="M40,200 L860,200 M40,128 L860,128"/>')
    g.append(f'<path class="tr" d="{zigzag((46, 164), (854, 164), 28, 20)}"/>')
    g.append('<path class="kr" d="M40,120 L500,120 M470,114 L860,114"/>')
    g.append('<path class="gz" d="M470,120 L500,120"/>')
    for x in (200, 486, 700):                                                  # mekanik tespit
        g.append(f'<path class="o" d="M{x - 12},{120 if x != 700 else 114} L{x + 12},{120 if x != 700 else 114} M{x},{120} L{x},{214}"/>')
    g.append(bag("a", 330, 120, 250, 60, "TPO / PVC / EPDM MEMBRAN", 1, uz=30))
    g.append(bag("b", 486, 116, 530, 84, "KAYNAKLI BİNDİRME", 1, uz=30))
    g.append(bag("c", 620, 164, 660, 290, "ISI YALITIMI", 1, uz=40))
    g.append(bag("d", 700, 170, 760, 30, "MEKANİK TESPİT", 1, uz=20))
    g.append(bag("e", 150, 206, 110, 290, "BUHAR KESİCİ", 1, sag=False, uz=40))
    g.append(bag("f", 380, 232, 400, 290, "TRAPEZ SAC TAŞIYICI", 1, uz=40))
    return _svg("c-membran", "0 10 960 300", "Sentetik membran çatı kesiti", g)


# ---------------------------------------------------------------------------------------------- panel arası ışıklık
def isiklik():
    g = []
    for x0, x1 in ((40, 330), (570, 860)):
        g.append(f'<path class="k" d="M{x0},160 L{x1},160 M{x0},226 L{x1},226"/>')
        g.append(f'<path class="tr" d="{zigzag((x0 + 6, 193), (x1 - 6, 193), 26, 18)}"/>')
    # polikarbonat çok cidarlı levha: panel kotunda, iç hücreler
    g.append('<path class="kr" d="M320,160 L580,160 M320,226 L580,226"/>')
    g.append(f'<path class="i" d="{" ".join(f"M{x},160 L{x},226" for x in range(340, 580, 20))}"/>')
    g.append('<path class="i" d="M330,193 L570,193"/>')
    g.append('<path class="o" d="M330,152 L330,234 M570,152 L570,234"/>')
    # ışık okları
    for x in (380, 450, 520):
        g.append(_ok(x - 40, 50, x, 140))
        g.append(_ok(x, 240, x + 30, 300, "gz"))
    g.append(bag("a", 450, 193, 560, 80, "POLİKARBONAT · UV KORUMALI", 1, uz=30))
    g.append(bag("b", 150, 193, 110, 280, "SANDVİÇ PANEL", 1, sag=False, uz=40))
    g.append(bag("c", 570, 226, 640, 280, "PANELLE AYNI KOTTA BİRLEŞİM", 1, uz=30))
    return _svg("c-isiklik", "0 30 900 290", "Panel arası polikarbonat ışıklık kesiti", g)


# ---------------------------------------------------------------------------------------------- duman tahliye
def duman_tahliye():
    g = []
    g.append('<path class="k" d="M60,300 L840,300"/>')
    g.append(_toprak(60, 840, 300))
    g.append('<path class="k" d="M100,300 L100,110 L380,70 M520,70 L800,110 L800,300"/>')
    # kapak: açık kanatlar
    g.append('<path class="o" d="M380,70 L380,52 L520,52 L520,70"/>')
    g.append('<path class="kr" d="M380,52 L330,-10 M520,52 L570,-10"/>')
    # duman ve hava
    g.append(f'<path class="gz" d="M300,230 C330,180 420,170 450,110 C470,70 440,40 450,-20"/>')
    g.append(f'<path class="gz" d="M600,230 C570,180 480,170 450,110"/>')
    g.append(_ok(450, 20, 450, -40, "kr"))
    g.append(_ok(20, 270, 96, 270))
    g.append(_ok(880, 270, 804, 270))
    g.append('<path class="i" d="M100,250 L100,290 M800,250 L800,290"/>')
    g.append(bag("a", 350, 20, 250, 0, "AÇILIR KANAT · DUMAN ÇIKIŞI", 1, sag=False, uz=40))
    g.append('<text class="yz" x="20" y="258">HAVA GİRİŞİ</text><text class="yz" x="880" y="258" text-anchor="end">HAVA GİRİŞİ</text>')
    g.append(bag("c", 450, 110, 620, 110, "SICAK GAZ · TERMİK YÜKSELME", 1, uz=20))
    g.append('<text class="yz olc" x="450" y="285" text-anchor="middle">DUMANSIZ KATMAN · TAHLİYE YOLU</text>')
    return _svg("c-duman", "0 -60 900 380", "Doğal duman tahliyesi şeması", g)


# ---------------------------------------------------------------------------------------------- kaset cephe (düşey kesit)
def kaset_cephe():
    g = []
    # taşıyıcı duvar / konstrüksiyon (solda), yalıtım, alt konstrüksiyon, hava boşluğu, kasetler
    g.append('<path class="k" d="M120,20 L120,340"/>')
    g.append('<path class="tr" d="' + " ".join(f"M{x},20 L{x - 30},50" for x in range(70, 120, 12)) + '"/>')
    g.append(f'<path class="tr" d="{zigzag((150, 26), (150, 334), 22, 18)}"/>')
    g.append('<path class="o" d="M126,20 L126,340 M176,20 L176,340"/>')
    for y in (60, 180, 300):
        g.append(f'<path class="o" d="M176,{y} L230,{y} L230,{y + 16} L200,{y + 16}"/>')   # konsol + ray
    g.append('<path class="o" d="M230,20 L230,340"/>')
    for y0 in (24, 134, 244):                                                                  # kaset panolar
        g.append(f'<path class="k" d="M290,{y0} L270,{y0} L270,{y0 + 100} L290,{y0 + 100}"/>')
        g.append(f'<path class="kr" d="M290,{y0} L290,{y0 + 100}"/>')
        g.append(f'<path class="o" d="M270,{y0 + 8} L240,{y0 + 8} L240,{y0 + 18}"/>')          # askı kancası
    g.append(_ok(250, 330, 250, 250, "gz"))
    g.append(_ok(250, 120, 250, 30, "gz"))
    g.append(bag("a", 290, 70, 380, 60, "METAL KASET PANEL", 1))
    g.append(bag("b", 240, 146, 380, 140, "ASKI · GİZLİ BAĞLANTI", 1))
    g.append(bag("c", 250, 200, 380, 220, "HAVALANDIRMA BOŞLUĞU", 1))
    g.append(bag("d", 230, 300, 380, 300, "ALT KONSTRÜKSİYON", 1))
    g.append(bag("e", 150, 250, 60, 360, "ISI YALITIMI", 1, sag=False, uz=20))
    g.append(bag("f", 120, 100, 60, 150, "TAŞIYICI", 1, sag=False, uz=20))
    return _svg("c-kaset", "-80 0 820 380", "Havalandırmalı kaset cephe düşey kesiti", g)


# ---------------------------------------------------------------------------------------------- cephe karolajı (görünüş)
def karolaj():
    g = []
    g.append('<path class="k" d="M40,320 L860,320"/>')
    g.append(_toprak(40, 860, 320))
    for x in (80, 340, 600, 860 - 40):
        g.append(f'<path class="k" d="M{x - 5},320 L{x - 5},40 M{x + 5},320 L{x + 5},40"/>')
    for y in (80, 150, 220, 290):
        g.append(f'<path class="o" d="M80,{y} L820,{y}"/>')
    # sağ tarafta panel kaplanmış kısım
    for x in range(600, 820, 44):
        g.append(f'<path class="i dolgu" d="M{x},40 L{x + 44},40 L{x + 44},320 L{x},320 Z"/>')
    g.append(olcu(80, 340, 360, "AKS ARALIĞI · STATİK HESABA GÖRE", 1))
    g.append(bag("a", 340, 60, 380, 20, "KOLON", 1, uz=30))
    g.append(bag("b", 470, 150, 540, 20, "YATAY KAROLAJ", 1, uz=20))
    g.append(bag("c", 700, 250, 640, 370, "SANDVİÇ PANEL KAPLAMA", 1, uz=40))
    return _svg("c-karolaj", "0 0 900 400", "Cephe karolajı görünüşü", g)


# ---------------------------------------------------------------------------------------------- temel yalıtımı: bohçalama
def temel_bohcalama():
    g = []
    g.append(_toprak(20, 880, 312))
    g.append('<path class="o" d="M20,312 L880,312"/>')
    g.append('<path class="o" d="M60,300 L840,300 M60,312 L60,300 M840,312 L840,300"/>')      # grobeton
    g.append('<path class="kr" d="M60,294 L840,294"/>')                                        # 1. kat
    g.append('<path class="kr" d="M60,288 L840,288"/>')                                        # 2. kat
    g.append('<path class="k" d="M120,282 L780,282 L780,200 L720,200 L720,40 M180,40 L180,200 L120,200 L120,282 M230,40 L230,200 L670,200 L670,40"/>')  # radye + perde
    g.append('<path class="kr" d="M112,288 L112,192 L172,192 L172,40 M788,288 L788,192 L728,192 L728,40"/>')  # perde yalıtımı
    g.append('<path class="gz" d="M104,288 L104,184 L164,184 L164,40 M796,288 L796,184 L736,184 L736,40"/>')  # koruma keçesi
    g.append('<path class="i" d="M60,288 L40,288 L40,250"/>')                                # 1 m membran fazlalığı
    g.append(bag("a", 300, 291, 320, 350, "2 KAT POLYESTER KEÇE TAŞIYICILI BİTÜMLÜ MEMBRAN", 1, uz=20))
    g.append(bag("b", 500, 306, 520, 380, "GROBETON", 1, uz=20))
    g.append(bag("c", 450, 240, 450, 120, "RADYE TEMEL", 1, uz=30))
    g.append(bag("d", 172, 120, 260, 100, "PERDE YALITIMI", 1, uz=20))
    g.append(bag("e", 796, 120, 840, 60, "KORUMA KEÇESİ", 1, uz=20))
    g.append(bag("f", 40, 270, -10, 356, "BİNDİRME PAYI", 1, uz=20))
    return _svg("c-temel", "-40 20 1080 380", "Temel yalıtımı, bohçalama yöntemi şematik kesiti", g)


# ---------------------------------------------------------------------------------------------- sac işleme: aksesuar profilleri
def sac_profilleri():
    g = []
    sekiller = [
        ("OLUK", [(40, 80), (40, 200), (170, 200), (170, 80), (185, 80)]),
        ("MAHYA", [(240, 190), (310, 120), (380, 190)]),
        ("DIŞ KÖŞE", [(450, 80), (450, 200), (570, 200)]),
        ("DAMLALIK", [(640, 100), (760, 100), (760, 150), (740, 170)]),
        ("SEMER", [(800, 190), (820, 190), (830, 150), (870, 150), (880, 190), (900, 190)]),
    ]
    for i, (ad, pts) in enumerate(sekiller):
        g.append(f'<path class="k" d="{serit(pts, 3)}"/>')
        xs = [p[0] for p in pts]
        g.append(f'<text class="yz" x="{(min(xs) + max(xs)) / 2}" y="250" text-anchor="middle">{ad}</text>')
    g.append(olcu(40, 900, 300, "KESİM VE BÜKÜM · 3,00 m BOYA KADAR · 0,40–5,50 mm SAC", 1))
    return _svg("c-sac", "0 40 940 290", "Sac aksesuar profilleri", g)


# ---------------------------------------------------------------------------------------------- mühendislik: shop drawing planı
def shop_drawing():
    g = []
    g.append('<path class="k" d="M60,40 L840,40 L840,280 L60,280 Z"/>')
    for i, x in enumerate(range(60, 840, 52)):
        g.append(f'<path class="i" d="M{x},40 L{x},280"/>')
        g.append(f'<text class="yz olc" x="{x + 26}" y="164" text-anchor="middle">P{i + 1:02d}</text>')
    for x in (216, 424, 632):
        g.append(f'<rect class="kr" x="{x + 4}" y="90" width="44" height="40"/>')
        g.append(f'<rect class="kr" x="{x + 4}" y="190" width="44" height="40"/>')
    g.append('<path class="eks" d="M60,20 L60,300 M840,20 L840,300 M20,160 L880,160"/>')
    g.append(olcu(60, 840, 320, "TOPLAM BOY · SAHADAN ALINAN ÖLÇÜ", 1))
    g.append(olcu(60, 112, 20, "PANEL", 1, uz=8))
    g.append(bag("a", 446, 110, 500, 0, "IŞIKLIK YERLEŞİMİ", 1, uz=20))
    g.append(bag("b", 86, 230, 110, 360, "PANEL NO · ÜRETİM BOYU", 1, uz=20))
    return _svg("c-shop", "0 -30 900 410", "Shop drawing örneği: çatı panel yerleşim planı", g)
