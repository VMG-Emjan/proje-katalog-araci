"""Katalog HTML'ini üretir: cikti/katalog.html (tüm sayfalar) veya --ornek ile cikti/ornek.html.
Akış: sayfa planı (PLAN) → sayfa numaraları → her sayfa fonksiyonu bir <section class="sayfa"> döndürür.
"""
import html
import math
import re
import sys

import segno

import alt_bilgi
import cizimler
import cizimler_ek
import icerik
import ortak
import referans_duzelt as rd

KATALOG_YILI = "2026"
G = "../gorseller/"                         # cikti/ klasöründen göreli
B = icerik.BOLUMLER


def e(s):
    return html.escape(str(s), quote=True)


def gorsel(anahtar):
    return f"{G}{anahtar}.jpg"


def figur(anahtar, altyazi="", kod="", sinif=""):
    # föy/site dili (2026-10 revizyonu): numara yok, "Proje fotoğrafı · …" altyazısı; görseller yalnız firmanın kendi uygulamaları
    alt = f'<figcaption>Proje fotoğrafı · {e(altyazi)}</figcaption>' if altyazi else ""
    return f'<figure class="{sinif}"><img src="{gorsel(anahtar)}" alt="{e(altyazi)}">{alt}</figure>'


def olcu(metin, sinif=""):
    return f'<div class="olcu {sinif}"><i></i><i></i><span>{e(metin)}</span></div>'


def etiket(bolum, bolumler=None):
    """Bölüm etiketi: [03 // Çatı sistemleri] — katalog kodlarının (S-01, P-01…) yerine."""
    # kullanıcı (2026-11-24): başlıklardaki [01 // …] etiketine gerek yok, bölüm zaten sayfa üstünde yazıyor → boş
    return ""


def ust(bolum):
    # sağda yalnız bölüm (revize 2026-11-11: "Kurumsal · Kurumsal Katalog 2026" tekrarı kalktı)
    no, ad = B[bolum]
    return (f'<header class="ust"><span class="marka-sol">Örnek Yapı</span>'
            f'<span class="marka">{no} · {e(ad)}</span></header>')


def yeniden_eskiye(kayitlar):
    """Proje sayfaları yeniden eskiye (kullanıcı, 2026-10-07): kayitlar = [(slug, yil, alan, yarim_mi)] → [[slug] | [a, b]].
    Aynı yılda alanı büyük önce; yılı bilinmeyenler sonda. Yarım sayfalık projeler kendi aralarında aynı sırayla ikişer eşlenir,
    çift sayfa eşin ilk projesinin yerine girer. Katalog ve tanıtım ortak kullanır."""
    sira = lambda k: (0 if k[1] else 1, -int(k[1] or 0), -int((k[2] or "0").replace(".", "") or 0))
    yarim = sorted([k for k in kayitlar if k[3]], key=sira)
    assert len(yarim) % 2 == 0, "yarım sayfalık proje sayısı çift olmalı"
    ogeler = [(sira(k), [k[0]]) for k in kayitlar if not k[3]] + [(sira(a), [a[0], b[0]]) for a, b in zip(yarim[::2], yarim[1::2])]
    return [g for _, g in sorted(ogeler, key=lambda o: o[0])]


def proje_gruplari():
    """Katalogdaki öne çıkan projeler sayfa sırasıyla: icerik.TAM_SAYFA tam, icerik.YARIM_SAYFA'daki projeler yarım sayfa."""
    P = icerik.PROJELER
    yarim = {s for cift in icerik.YARIM_SAYFA for s in cift}
    return yeniden_eskiye([(k, P[k]["yil"], P[k]["alan"], k in yarim) for k in list(icerik.TAM_SAYFA) + sorted(yarim)])


# Kapak tasarım öğeleri (2026-11-24: kapaklar "sunum dosyası" gibi değil, katalog kapağı gibi)
# Çatı motifi: logodaki kırmızı + koyu çatı şeritleri sayfa ölçeğinde (CSS .cati-blok); koyu blokta trapez sac dokusu.
SISTEM_SATIRI = ["Sandviç panel", "Membranlı çatı", "Kenet sistemler", "Cephe kaplama", "Işıklık ve duman tahliye", "Sac işleme"]
# Arka kapak mozaiği: gizli olmayan projeler (görsel, altyazı); arada rakam karosu
MOZAIK = [("proje/proje-a-1", "Proje A · Şehir 1"), ("proje/proje-b-1", "Proje B · Şehir 2"),
          ("proje/proje-c-1", "Proje C · Şehir 3"), ("proje/proje-a-2", "Proje A · Şehir 1")]


def cati_blok(ic, sinif=""):
    """Çatı motifli koyu blok: arkada kırmızı şerit, önde çatı eğimli koyu zemin (trapez dokulu)."""
    return f'<div class="cati-blok {sinif}"><i class="cati-k"></i><div class="cati-d">{ic}</div></div>'


def sistem_satiri():
    return '<p class="sistem-satiri">' + "<i></i>".join(f"<span>{e(s)}</span>" for s in SISTEM_SATIRI) + "</p>"


def mozaik(rakamlar):
    r = next(x for x in rakamlar if "proje" in x["etiket"].lower())
    karo = (f'<div class="karo-rakam"><b>{r["deger"]}{e(r["ek"])}</b><span>{e(r["etiket"].lower())}</span>'
            '<em>çatı ve cephe projesi, Türkiye ve yurt dışı</em></div>')
    fotolar = [f'<figure><img src="{gorsel(a)}" alt="{e(t)}"><figcaption>{e(t)}</figcaption></figure>' for a, t in MOZAIK]
    return '<div class="mozaik">' + "".join(fotolar[:2]) + karo + "".join(fotolar[2:]) + "</div>"


ORTAK_LOGO = {"Tedarikçi A": "tedarikci-a", "Tedarikçi B": "tedarikci-b", "Tedarikçi C": "tedarikci-c"}

# arka kapak sosyal medya simgeleri (tek renk, 24×24)
SOSYAL_SIMGE = {
    "LinkedIn": ('<svg viewBox="0 0 24 24"><rect width="24" height="24" rx="4" fill="currentColor"/><path fill="#fff" '
                 'd="M6.4 9.6h2.7V18H6.4zM7.75 5.4a1.55 1.55 0 1 1 0 3.1 1.55 1.55 0 0 1 0-3.1zM10.9 9.6h2.6v1.15c.4-.7 '
                 '1.3-1.4 2.7-1.4 2.85 0 3.4 1.85 3.4 4.3V18h-2.7v-3.9c0-.95 0-2.15-1.3-2.15s-1.55 1.05-1.55 2.1V18h-2.7z"/></svg>'),
    "Instagram": ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1"><rect x="2.3" y="2.3" '
                  'width="19.4" height="19.4" rx="5.6"/><circle cx="12" cy="12" r="4.4"/><circle cx="17.6" cy="6.4" r=".6" '
                  'fill="currentColor" stroke-width="1.2"/></svg>'),
    "Facebook": ('<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="12" fill="currentColor"/><path fill="#fff" '
                 'd="M13.3 20v-6.6h2.2l.35-2.6H13.3V9.2c0-.75.2-1.25 1.3-1.25h1.35V5.6c-.25 0-1.05-.1-2-.1-2 0-3.35 '
                 '1.2-3.35 3.45v1.85H8.4v2.6h2.2V20z"/></svg>'),
}


def sosyal_hesap(ad, url):
    """Profil adresinden görünen hesap adı: instagram.com/ornekyapi/ → @ornekyapi."""
    son = url.rstrip("/").rsplit("/", 1)[-1]
    return f"@{son}" if ad == "Instagram" else son


YILSIZ = "Diğer referanslar"
# (2026-11-12 denetim) kelime sınırı şart: sınırsız hâli "Taşımacılık" → "Tımacılık" gibi kelime içi kesmeler yapıyordu
HUKUKI = re.compile(r"(?:(?<=\s)|^)(?:A\.?Ş\.?|Aş\.?)(?=\s|$)|\s*(?:Ltd\.?\s*Şti\.?|LTD\.?\s*ŞTİ\.?)|\s+San(?:ayi)?(?![a-zçğıöşü]).*$|\s*Sanayi\s+ve\s+Tic.*$"
                    r"|\s*İnşaat\s+(?:Taah|Sanayi|Ticaret).*$|\s*Anonim\s+Şirketi.*$", re.I)


def referans_adi(r):
    """Referans listesi satırı: proje adı; ad kısaysa ve işveren adında geçmiyorsa sade işveren adı eklenir."""
    ad = r["ad"].strip()
    isv = HUKUKI.sub("", r["isveren"] or "").strip(" –-,.")
    if isv and len(ad) < 34 and isv.split()[0].lower() not in ad.lower():
        ad = f"{ad} — {isv}"
    return ad


class Katalog:
    """Sayfa numaralarını ve içindekiler haritasını tutar."""

    def __init__(self):
        self.firma = ortak.oku_json(ortak.FIRMA_JSON)["firma"]
        self.veri = ortak.oku_json(ortak.VERI / "katalog.json")
        self.no = {}           # kimlik → sayfa no
        self.toplam = 0

    def antet(self, kimlik, baslik, bolum):
        # sayfa altı: "Örnek Yapı · Başlık" ve sayfa no; iki çizgi ortada renkli logo işaretine dönüşür (alt_bilgi.py, 2026-10-07)
        # sayfa no yalnız sayı (revize 2026-11-11: "08 / 34" değil "8")
        return (f'<footer class="antet logo-cizgi">{alt_bilgi.antet_svg(alt_bilgi.EN_DIKEY)}<span>Örnek Yapı · {e(baslik)}</span>'
                f'<b>{self.no[kimlik]}</b></footer>')

    # -------------------------------------------------------------------------------------------- yardımcı bloklar
    @staticmethod
    def kunye(baslik, satirlar, sag=""):
        dl = "".join(f"<dt>{e(k)}</dt><dd>{e(v)}</dd>" for k, v in satirlar)
        return f'<div class="kunye"><div class="baslik"><span>{e(baslik)}</span></div><dl>{dl}</dl></div>'

    @staticmethod
    def pafta(svg, kod, baslik, sinif=""):
        return (f'<div class="pafta {sinif}"><div class="cizim-alan">{svg}</div>'
                f'<div class="serit"><span>{e(baslik)}</span><span class="bos"></span>'
                f'<span>Şematik · ölçeksiz</span></div></div>')

    @staticmethod
    def proje_tablosu(satirlar, baslik="Uygulandığı projeler"):
        tr = "".join(f'<tr><td>{e(ad)}</td><td class="il">{e(il)}</td><td class="yil">{e(yil or "—")}</td>'
                     f'<td class="sayi">{e(m2)}<small>m²</small></td></tr>' for ad, il, yil, m2, _ in satirlar)
        return (f'<table class="liste"><thead><tr><th>{e(baslik)}</th><th>İl</th><th class="yil">Yıl</th><th class="sayi">Alan</th></tr></thead>'
                f'<tbody>{tr}</tbody></table>')

    # -------------------------------------------------------------------------------------------- sayfalar
    def kapak(self):
        """Sade kapak (revize 2026-11-11): üstte beyaz şeritte orijinal sloganlı logo (Logolar.pdf renkli sürüm), ortada
        tam genişlik proje fotoğrafı, altta koyu blokta başlık. "Kurumsal katalog" yalnız bir kez;
        adres, telefon ve rakam şeridi kapakta yok."""
        f = self.firma
        # revize 2026-11-24: kalın sloganlı logo, foto altyazısı fotoğrafın üzerinde, çatı motifli + trapez dokulu koyu blok
        govde = (
            f'<div class="k-ust"><img class="logo" src="{G}logo/logo-yatay-slogan-kalin.svg" alt="Örnek Yapı · Çatı ve cephe sistemleri">'
            f'<span class="k-yil">Kurumsal katalog<b>{KATALOG_YILI}</b></span></div>'
            f'<figure class="foto"><img src="{gorsel("proje/kapak-dron")}" alt="Proje A, havadan görünüm"></figure>'
            + cati_blok(f'<h1>Çatı ve Cephe Sistemleri</h1>'
                        f'<p class="slogan">{e(f["slogan"])}</p>' + sistem_satiri(), "k-cati")
        )
        return f'<section class="sayfa kapak kapak3" id="kapak">{govde}</section>'

    def icindekiler(self):
        satir = lambda k, ad, alt="": (f'<a class="ic-satir" href="#{k}"><span class="ad">{e(ad)}'
                                        f'{f"<small>{e(alt)}</small>" if alt else ""}</span><span class="nokta"></span>'
                                        f'<span class="no">{self.no[k]}</span></a>')
        S = icerik.SISTEMLER
        gruplar = [
            ("kurumsal", [satir("hakkimizda", "Hakkımızda"), satir("rakamlar", "Rakamlarla Örnek Yapı, vizyon ve misyon"),
                          satir("hizmetler", "Hizmet alanlarımız")]),
            ("muhendislik", [satir("muhendislik", "Danışmanlık ve shop drawing"), satir("sac-isleme", "Sac işleme merkezi")]),
            ("cati", [satir(f"s-{k}", S[k]["baslik"]) for k in icerik.SISTEM_SIRASI if S[k]["bolum"] == "cati"]),
            ("cephe", [satir(f"s-{k}", S[k]["baslik"]) for k in icerik.SISTEM_SIRASI if S[k]["bolum"] == "cephe"]),
            ("yalitim", [satir(f"s-{k}", S[k]["baslik"]) for k in icerik.SISTEM_SIRASI if S[k]["bolum"] == "yalitim"]),
            ("projeler", [satir(f"p-{g[0]}", icerik.PROJELER[g[0]]["baslik"], icerik.PROJELER[g[0]]["isveren"]) if len(g) == 1 else
                          satir(f"p-{g[0]}", f'{icerik.PROJELER[g[0]]["baslik"]} · {icerik.PROJELER[g[1]]["baslik"]}') for g in proje_gruplari()]),
            ("referanslar", [satir("referanslar-1", "Referans listesi", f"{len(self.referans_kayitlari())} iş")]),
            ("belgeler", [satir("belgeler", "Belgelerimiz ve iş ortaklarımız"), satir("arka-kapak", "İletişim")]),
        ]
        sol, sag = gruplar[:4], gruplar[4:]
        kol = lambda gs: "".join(f'<div class="ic-grup"><div class="ic-baslik"><b>{B[k][0]}</b>{e(B[k][1])}</div>{"".join(s)}</div>' for k, s in gs)
        govde = ('<div class="ic">' + ust("kurumsal") +
                 '<div class="bas"><h2>Katalog içeriği</h2></div>' +
                 f'<div class="ic-kolonlar"><div>{kol(sol)}</div><div>{kol(sag)}</div></div></div>'
                 + self.antet("icindekiler", "İçindekiler", "kurumsal"))
        return f'<section class="sayfa icindekiler" id="icindekiler">{govde}</section>'

    def hakkimizda(self):
        h = icerik.HAKKIMIZDA
        ilkeler = "".join(f'<div><b>{e(a)}</b><span>{e(b)}</span></div>' for a, b in h["ilkeler"])
        govde = ('<div class="ic">' + ust("kurumsal") +
                 f'<div class="bas">' + etiket("kurumsal") + f'<h2>{e(h["baslik"])}</h2><p class="alt-baslik">{e(h["alt_baslik"])}</p></div>'
                 f'<div class="iki-kolon"><div><p class="giris">{e(h["giris"])}</p>'
                 + "".join(f"<p>{e(p)}</p>" for p in h["metin"]) +
                 f'</div><div>{figur("genel/hakkimizda", "Proje B · 2024", "01", "dikey")}</div></div>'
                 + olcu("İlkelerimiz", "kirmizi") +
                 f'<div class="ilkeler">{ilkeler}</div>'
                 f'<div class="yapi-tipleri"><div class="etiket">Hizmet verdiğimiz yapılar</div>'
                 f'<div class="etiketler">' + "".join(f"<span>{e(t)}</span>" for t in h["yapi_tipleri"]) + '</div></div>'
                 '</div>' + self.antet("hakkimizda", "Hakkımızda", "kurumsal"))
        return f'<section class="sayfa hakkimizda" id="hakkimizda">{govde}</section>'

    # Rakamlarla Örnek Yapı kolajı (revize 2026-11-11: tek görsel yerine birden fazla iş): (görsel, altyazı); ilki büyük
    KOLAJ = [("proje/proje-a-1", "Proje A · Şehir 1"), ("proje/proje-b-1", "Proje B · Şehir 2"),
             ("proje/proje-c-1", "Proje C · Şehir 3"), ("proje/proje-d-1", "Proje D · Şehir 1"),
             ("proje/proje-a-3", "Proje A · Şehir 1")]

    def rakamlar(self):
        r = self.veri["rakamlar"]
        buyuk = "".join(f'<div><div class="sayi">{e(f"{x["deger"]:,}".replace(",", "."))}<em>{e(x["ek"])}</em></div>'
                        f'<div class="etiket">{e(x["etiket"])}</div></div>' for x in r)
        # il dağılımı, katalogda görünen (düzeltilmiş, tekrarı ayıklanmış) referans listesinden sayılır
        ile_gore = {}
        for _, kayit, _ in self.referans_kayitlari():
            if kayit["il"]:
                ile_gore[kayit["il"]] = ile_gore.get(kayit["il"], 0) + 1
        iller = sorted(ile_gore.items(), key=lambda kv: (-kv[1], kv[0]))[:10]
        kolaj = "".join(f'<figure><img src="{gorsel(a)}" alt="{e(t)}"><figcaption>{e(t)}</figcaption></figure>' for a, t in self.KOLAJ)
        vm = lambda baslik, paragraflar: (f'<div class="vm"><span class="kod">{baslik}</span>'
                                          + "".join(f"<p>{e(p)}</p>" for p in paragraflar) + "</div>")
        en = iller[0][1]
        cubuk = "".join(f'<div class="cubuk"><span class="ad">{e(il)}</span><span class="c"><i style="width:{v / en * 100:.1f}%"></i></span>'
                        f'<span class="v">{v}</span></div>' for il, v in iller)
        govde = ('<div class="ic">' + ust("kurumsal") +
                 '<div class="bas">' + etiket("kurumsal") + '<h2>Rakamlarla Örnek Yapı</h2></div>'
                 f'<div class="buyuk-rakamlar">{buyuk}</div>'
                 f'<div class="kolaj">{kolaj}</div>'
                 '<div class="iki-kolon rakam-alt">'
                 f'<div>{vm("Vizyonumuz", icerik.VIZYON_UZUN)}{vm("Misyonumuz", icerik.MISYON_UZUN)}</div>'
                 f'<div><div class="kunye"><div class="baslik"><span>Referans listesinde iller</span><span>ilk 10</span></div>{cubuk}</div>'
                 # toplam kayıt / il / işveren sayıları katalogda yazılmaz (2026-10-06)
                 '<p class="dipnot">İl dağılımı, referans listesinde il bilgisi olan kayıtlara göredir.</p></div></div>'
                 '</div>' + self.antet("rakamlar", "Rakamlarla Örnek Yapı", "kurumsal"))
        return f'<section class="sayfa rakamlar" id="rakamlar">{govde}</section>'

    def hizmetler(self):
        S = icerik.SISTEMLER
        grup = lambda baslik, no, ogeler: (f'<div class="h-grup"><div class="h-baslik"><b>{no}</b>{e(baslik)}</div>'
                                           + "".join(f'<a href="#{k}"><span>{e(ad)}</span><span class="no">{self.no[k]}</span></a>' for k, ad in ogeler)
                                           + "</div>")
        sis = lambda b: [(f"s-{k}", S[k]["baslik"]) for k in icerik.SISTEM_SIRASI if S[k]["bolum"] == b]
        govde = ('<div class="ic">' + ust("kurumsal") +
                 '<div class="bas">' + etiket("kurumsal") + '<h2>Hizmet alanlarımız</h2>'
                 '<p class="alt-baslik">Projelendirmeden üretime, montajdan teslime tek elden çatı ve cephe çözümleri</p></div>'
                 f'<div class="pafta hizmet-cizim"><div class="cizim-alan">{cizimler.kapak_kesit()}</div>'
                 '<div class="serit"><span>Çatı ve cephe kabuğu — sistemlerin yeri</span><span class="bos"></span><span>Şematik · ölçeksiz</span></div></div>'
                 '<div class="h-gruplar">'
                 + grup("Mühendislik ve üretim", "02", [("muhendislik", "Danışmanlık"), ("muhendislik", "Shop drawing"), ("sac-isleme", "Sac işleme")])
                 + grup("Çatı sistemleri", "03", sis("cati"))
                 + grup("Cephe sistemleri", "04", sis("cephe"))
                 + grup("Yalıtım", "05", sis("yalitim") + [("s-membran", "Membran su yalıtımı")])
                 + '</div></div>' + self.antet("hizmetler", "Hizmet alanlarımız", "kurumsal"))
        return f'<section class="sayfa hizmetler" id="hizmetler">{govde}</section>'

    def muhendislik(self):
        m = icerik.MUHENDISLIK
        bloklar = "".join(f'<div><div class="blok-baslik">{e(b)}</div><ul>' + "".join(f"<li>{e(x)}</li>" for x in xs) + "</ul></div>"
                          for b, xs in m["bloklar"])
        govde = ('<div class="ic">' + ust("muhendislik") +
                 f'<div class="ust-blok"><div>' + etiket("muhendislik") + f'<h2>{e(m["baslik"])}</h2>'
                 f'<p class="alt-baslik">{e(m["alt_baslik"])}</p><p class="giris">{e(m["giris"])}</p></div>'
                 f'<div>{figur("genel/muhendislik", "Proje C · Şehir 3", "01", "dikey")}</div></div>'
                 + self.pafta(cizimler_ek.shop_drawing(), m["kod"], "SHOP DRAWING örneği — çatı panel yerleşim planı", "yuksek") +
                 f'<div class="bloklar">{bloklar}</div>'
                 '</div>' + self.antet("muhendislik", m["baslik"], "muhendislik"))
        return f'<section class="sayfa muhendislik sistem" id="muhendislik">{govde}</section>'

    def sac_isleme(self):
        s = icerik.SAC_ISLEME
        g = s["gorseller"]
        govde = ('<div class="ic">' + ust("muhendislik") +
                 f'<div class="ust-blok"><div>' + etiket("muhendislik") + f'<h2>{e(s["baslik"])}</h2>'
                 f'<p class="alt-baslik">{e(s["alt_baslik"])}</p><p class="giris">{e(s["giris"])}</p></div>'
                 f'<div>{self.kunye("Atölye bilgileri", s["kunye"], s["kod"])}</div></div>'
                 + self.pafta(cizimler_ek.sac_profilleri(), s["kod"], "Tipik aksesuar profilleri", "alcak") +
                 '<div class="fotolar dortlu">' + "".join(figur(a, t, f"{i + 1:02d}") for i, (a, t) in enumerate(g)) + '</div>'
                 f'<div class="urunler"><div class="etiket">Ürettiğimiz parçalar</div><div class="etiketler">'
                 + "".join(f"<span>{e(u)}</span>" for u in s["urunler"]) + '</div></div>'
                 '</div>' + self.antet("sac-isleme", s["baslik"], "muhendislik"))
        return f'<section class="sayfa sac sistem" id="sac-isleme">{govde}</section>'

    def sistem(self, slug):
        s = icerik.SISTEMLER[slug]
        modul, fn = s["cizim"]
        cizim = getattr(cizimler if modul == "cizimler" else cizimler_ek, fn)
        svg = cizim(kimlik=f"c-{slug}", bulutlu=False) if fn == "kenet_detay" else cizim()
        g = s["gorseller"]
        fotolu = bool(g)
        parcalar = ['<div class="ic">', ust(s["bolum"]),
                    f'<div class="ust-blok"><div>{etiket(s["bolum"])}<h2>{e(s["baslik"])}</h2>'
                    f'<p class="alt-baslik">{e(s["alt_baslik"])}</p><p class="giris">{e(s["giris"])}</p></div>'
                    f'<div>{self.kunye("Sistem özeti", s["kunye"], s["kod"])}</div></div>',
                    self.pafta(svg, s["kod"], s["cizim_baslik"], "" if fotolu else "buyuk")]
        if fotolu:
            parcalar.append('<div class="fotolar">' + "".join(figur(a, t, f"{i + 1:02d}") for i, (a, t) in enumerate(g)) + "</div>")
        metin = "".join(f"<p>{e(p)}</p>" for p in s["metin"])
        if s["projeler"]:
            sag = self.proje_tablosu(s["projeler"])
        else:
            sag = ('<div class="adimlar"><div class="blok-baslik">Uygulama adımları</div><ol>'
                   + "".join(f"<li>{e(a)}</li>" for a in s.get("adimlar", [])) + "</ol></div>")
        parcalar.append(f'<div class="alt-blok"><div class="metin">{metin}</div>{sag}</div></div>')
        parcalar.append(self.antet(f"s-{slug}", s["baslik"], s["bolum"]))
        return f'<section class="sayfa sistem" id="s-{slug}">{"".join(parcalar)}</section>'

    def proje(self, slug, kod):
        p = icerik.PROJELER[slug]
        g = p["gorseller"]
        satirlar = [("İşveren", p["isveren"]), ("Yer", p["yer"]), ("Yıl", p["yil"]), ("Sektör", p["sektor"]), ("Durum", p["durum"])]
        govde = (
            '<div class="ic">' + ust("projeler") + '</div>'
            f'<figure class="foto-ana"><img src="{gorsel(g[0])}" alt="{e(p["baslik"])}"></figure>'
            f'<div class="icerik"><div>{etiket("projeler")}<h2>{e(p["baslik"])}</h2>'
            f'<p class="isveren">{e(p["isveren"])}</p><p class="metin">{e(p["metin"])}</p>'
            f'<div class="etiketler">' + "".join(f"<span>{e(k)}</span>" for k in p["kapsam"]) + '</div></div>'
            f'<div><div class="etiket">Uygulama alanı</div><div class="buyuk-sayi">{e(p["alan"])}<small>m²</small></div>'
            f'{self.kunye("Proje bilgileri", satirlar)}</div></div>'
            f'<div class="alt-fotolar">' + "".join(figur(a) for a in g[1:4]) + '</div>'
            + self.antet(f"p-{slug}", p["baslik"], "projeler")
        )
        return f'<section class="sayfa proje" id="p-{slug}">{govde}</section>'

    def proje_cift(self, a, b, kodlar):
        def blok(slug, kod):
            p = icerik.PROJELER[slug]
            alan = f'<span class="alan">{e(p["alan"])}<small>m²</small></span>' if p["alan"] else ""
            meta = " · ".join(x for x in (p["isveren"], p["yer"], p["yil"]) if x)
            return (f'<div class="yarim" id="p-{slug}"><div class="yarim-foto">{figur(p["gorseller"][0])}{figur(p["gorseller"][1])}</div>'
                    f'<div class="yarim-metin"><div><h3>{e(p["baslik"])}</h3>'
                    f'<p class="meta">{e(meta)}</p></div>{alan}'
                    f'<div class="etiketler">' + "".join(f"<span>{e(k)}</span>" for k in p["kapsam"]) + '</div></div></div>')
        govde = ('<div class="ic">' + ust("projeler") + blok(a, kodlar[0]) + blok(b, kodlar[1]) + '</div>'
                 + self.antet(f"p-{a}", f'{icerik.PROJELER[a]["baslik"]} · {icerik.PROJELER[b]["baslik"]}', "projeler"))
        return f'<section class="sayfa proje-cift">{govde}</section>'

    # -------------------------------------------------------------------------------------------- referans listesi
    # tarayıcıda ölçülen değerler (mm): sütun yüksekliği, satır ve başlık yükseklikleri
    # (2026-10-07, Calibri + ferah satırlar: sütun 256 / ilk sayfa 221,8; satır 4,77 + her ek satır 3,21; yıl başlığı 9,28;
    #  ad sütunu 51 mm ≈ 45–49 karakter)
    SUTUN_MM = 253
    ILK_SAYFA_MM = 219
    SATIR_MM, EK_SATIR_MM, BASLIK_MM = 4.8, 3.22, 9.3
    HARF_SATIR = 44

    def referans_kayitlari(self):
        """Katalogda görünen referanslar: [(taban ad, kayıt, görünen ad)] — referans_duzelt.py düzeltmeleri uygulanmış,
        malzeme satışı / numune kayıtları çıkarılmış, aynı işin yılsız tekrarları ayıklanmış (revize 2026-11-11)."""
        if getattr(self, "_ref", None) is None:
            ham = []
            for r in self.veri["referanslar"]:
                if rd.cikar_mi(r):
                    continue
                el = rd.elle(r)
                taban = el or rd.sadelestir(r["ad"].strip())
                gorunen = el or referans_adi({**r, "ad": taban})
                ham.append((rd.kisalt(taban), r, rd.kisalt(gorunen)))
            for r in self.veri["eski_referanslar"]:
                ham.append((rd.kisalt(r["ad"]), r, rd.kisalt(referans_adi(r))))
            self._ref, self._ref_atilan = rd.tekrar_ayikla(ham)
        return self._ref

    def referans_ogeleri(self):
        ogeler = []
        gruplar = {}
        for _, r, ad in self.referans_kayitlari():
            gruplar.setdefault(r["yil"] or YILSIZ, []).append((ad, r))
        anahtarlar = sorted([k for k in gruplar if isinstance(k, int)], reverse=True)
        # yıl bilgisi olmayan web kayıtları 2017 öncesi eski listeden önce gelsin
        ilk_eski = max(r["yil"] for r in self.veri["eski_referanslar"])
        sira = [k for k in anahtarlar if k > ilk_eski] + [YILSIZ] + [k for k in anahtarlar if k <= ilk_eski]
        for k in sira:
            if k not in gruplar:
                continue
            ogeler.append(("baslik", str(k), len(gruplar[k])))
            for ad, r in sorted(gruplar[k], key=lambda x: rd.tr_sira(x[0])):
                ogeler.append(("satir", ad, r["il"], rd.m2(r)))
        return ogeler

    def referans_sayfalari(self):
        """Öğeleri sütunlara ve sayfalara böler: [[sütun1, sütun2], ...]."""
        yuk = lambda o: self.BASLIK_MM if o[0] == "baslik" else self.SATIR_MM + self.EK_SATIR_MM * (max(1, math.ceil(len(o[1]) / self.HARF_SATIR)) - 1)
        sayfalar, sutunlar, sutun, kalan = [], [], [], self.ILK_SAYFA_MM
        for o in self.referans_ogeleri():
            h = yuk(o)
            if h > kalan or (o[0] == "baslik" and kalan < 20):
                sutunlar.append(sutun)
                sutun = []
                if len(sutunlar) == 2:
                    sayfalar.append(sutunlar)
                    sutunlar = []
                kalan = self.ILK_SAYFA_MM if not sayfalar else self.SUTUN_MM
            sutun.append(o)
            kalan -= h
        sutunlar.append(sutun)
        sayfalar.append(sutunlar)
        return sayfalar

    def referanslar(self, sayfa_no, sutunlar, toplam_sayfa):
        def html_sutun(ogeler):
            h = []
            for o in ogeler:
                if o[0] == "baslik":
                    h.append(f'<div class="r-yil"><b>{e(o[1])}</b><span>{o[2]} iş</span></div>')
                else:
                    h.append(f'<div class="r-satir"><span class="ad">{e(o[1])}</span><span class="il">{e(o[2])}</span>'
                             f'<span class="m2">{f"<b>{e(o[3])}</b><small>m²</small>" if o[3] else ""}</span></div>')
            return "".join(h)
        kimlik = f"referanslar-{sayfa_no}"
        bas = ""
        if sayfa_no == 1:
            n = len(self.referans_kayitlari())
            # (revize 2026-11-11) kaynak açıklaması müşteriye yönelik değildi; yalnız alan notu kaldı
            bas = ('<div class="bas">' + etiket("referanslar") + '<h2>Referans listesi</h2>'
                   f'<p class="alt-baslik">{n} iş · yeniden eskiye, her yıl içinde alfabetik</p>'
                   '<p class="dipnot">Alan bilgisi, metrekaresi kayıtlı işler için verilmiştir.</p></div>')
        govde = ('<div class="ic">' + ust("referanslar") + bas +
                 f'<div class="r-kolonlar"><div class="r-kolon">{html_sutun(sutunlar[0])}</div>'
                 f'<div class="r-kolon">{html_sutun(sutunlar[1] if len(sutunlar) > 1 else [])}</div></div></div>'
                 + self.antet(kimlik, "Referans listesi", "referanslar"))
        return f'<section class="sayfa referans" id="{kimlik}">{govde}</section>'

    def belgeler(self):
        iso = [("iso-9001", "ISO 9001:2015", "Kalite yönetim sistemi"), ("iso-14001", "ISO 14001:2015", "Çevre yönetim sistemi"),
               ("iso-45001", "ISO 45001:2018", "İş sağlığı ve güvenliği"), ("iso-10002", "ISO 10002:2018", "Müşteri memnuniyeti")]
        belge = "".join(f'<figure class="belge"><img src="{G}belge/{a}.jpg" alt="{e(b)}"><figcaption><b>{e(b)}</b>{e(c)}</figcaption></figure>'
                        for a, b, c in iso)
        # çözüm ortakları logolarıyla (revize 2026-11-11); logolar tanıtımdaki tedarikçi sayfasıyla aynı dosyalar
        ortaklar = "".join(f'<div><img src="{G}logo/ortak/{ORTAK_LOGO[o]}.png" alt="{e(o)}"></div>'
                           for o in self.firma["cozum_ortaklari"]["liste"])
        isverenler = sorted({icerik.PROJELER[k]["isveren"].split(" – ")[0] for k in icerik.PROJELER} | set(self.firma["musteri_adlari"]["liste"]))
        govde = ('<div class="ic">' + ust("belgeler") +
                 '<div class="bas">' + etiket("belgeler") + '<h2>Belgelerimiz</h2>'
                 f'<p class="alt-baslik">Yönetim sistemi belgelerimiz {KATALOG_YILI} yılı için geçerlidir.</p></div>'
                 f'<div class="belgeler-dizi">{belge}</div>'
                 + olcu("Çözüm ortaklarımız", "kirmizi") +
                 f'<div class="ortaklar">{ortaklar}</div>'
                 + olcu("Birlikte çalıştığımız firmalardan bazıları") +
                 '<div class="etiketler isverenler">' + "".join(f"<span>{e(i)}</span>" for i in isverenler) + '</div>'
                 '</div>' + self.antet("belgeler", "Belgelerimiz ve iş ortaklarımız", "belgeler"))
        return f'<section class="sayfa belgeler" id="belgeler">{govde}</section>'

    def arka_kapak(self):
        """Açık zeminli arka kapak (revize 2026-11-11): orijinal dikey sloganlı logo, arka planda soluk teknik çizim
        (çatı-cephe kesiti), iletişim + simge ve hesap adıyla sosyal medya, QR. Kırmızı blok, © satırı ve QR altı yazı yok.
        Sınıf "arka-k": tanıtımın koyu .arka-kapak stilleri buna uygulanmaz."""
        f = self.firma
        qr = segno.make("https://www.example.com", error="m").svg_inline(scale=4, dark="#0E0E0E", light="#ffffff", border=0)
        sosyal = "".join(f'<a href="{e(s["url"])}">{SOSYAL_SIMGE[s["ad"]]}<span>{e(sosyal_hesap(s["ad"], s["url"]))}</span></a>'
                         for s in f["sosyal"])
        # revize 2026-11-24: teknik çizim yerine proje mozaiği, altta çatı motifli koyu bant
        govde = (f'<img class="logo" src="{G}logo/logo-dikey-slogan-kalin.svg" alt="Örnek Yapı · Çatı ve cephe sistemleri">'
                 + mozaik(self.veri["rakamlar"]) +
                 cati_blok('<a class="web" href="https://www.example.com">www.example.com</a>' + sistem_satiri(), "a-cati") +
                 f'<div class="iletisim"><p class="slogan">{e(f["slogan"])}</p>'
                 f'<div class="iletisim-govde"><dl><dt>Adres</dt><dd>{e(f["adres"])}</dd>'
                 f'<dt>Telefon</dt><dd><a href="{e(f["telefon_href"])}">{e(f["telefon"])}</a></dd>'
                 f'<dt>E-posta</dt><dd><a href="mailto:{e(f["eposta"])}">{e(f["eposta"])}</a></dd>'
                 f'<dt>Web</dt><dd><a href="https://www.example.com">www.example.com</a></dd></dl>'
                 f'<a class="qr" href="https://www.example.com">{qr}</a></div>'
                 f'<div class="sosyal">{sosyal}</div></div>')
        return f'<section class="sayfa arka-k arka-k3" id="arka-kapak">{govde}</section>'

    # -------------------------------------------------------------------------------------------- bölüm ayraçları
    def ayrac(self, kimlik, kod, baslik, metin, foto, altyazi, ogeler):
        """Bölüm ayraç sayfası (revize 2026-11-11: sistemler, öne çıkan projeler ve referanslar iç içe görünüyordu).
        Üstte tam genişlik fotoğraf; altta büyük bölüm numarası, başlık, kısa metin ve bölümün sayfa listesi."""
        liste = "".join(f'<a href="#{k}"><span>{e(ad)}</span><span class="no">{self.no[k]}</span></a>' for k, ad in ogeler)
        govde = (f'<figure class="foto"><img src="{gorsel(foto)}" alt="{e(altyazi)}"><figcaption>Proje fotoğrafı · {e(altyazi)}</figcaption></figure>'
                 f'<div class="ayrac-metin"><div><span class="ayrac-no">{e(kod)}</span><h2>{e(baslik)}</h2>'
                 f'<p>{e(metin)}</p></div><div class="ayrac-liste">{liste}</div></div>'
                 + self.antet(kimlik, baslik, "kurumsal"))
        return f'<section class="sayfa ayrac" id="{kimlik}">{govde}</section>'

    def ayrac_sistemler(self):
        S = icerik.SISTEMLER
        return self.ayrac("ayrac-sistemler", "03–05", "Çatı, cephe ve yalıtım sistemleri",
                          "Uyguladığımız sistemler; her biri için sistem özeti, şematik kesit ve sistemin uygulandığı "
                          "projelerden bir seçki.", "sistem/kenet-1", "Proje F · Şehir 3",
                          [(f"s-{k}", S[k]["baslik"]) for k in icerik.SISTEM_SIRASI])

    def ayrac_projeler(self):
        P = icerik.PROJELER
        ogeler = [(f"p-{g[0]}", P[g[0]]["baslik"] if len(g) == 1 else f'{P[g[0]]["baslik"]} · {P[g[1]]["baslik"]}')
                  for g in proje_gruplari()]
        return self.ayrac("ayrac-projeler", "06", "Öne çıkan projeler",
                          "Sanayi, enerji, ticaret ve kamu yapılarında üstlendiğimiz çatı ve cephe işlerinden "
                          "bir seçki; yeniden eskiye.", "proje/proje-b-2", "Proje B · Şehir 2", ogeler)

    def ayrac_referanslar(self):
        n = len(self.referans_kayitlari())
        return self.ayrac("ayrac-referanslar", "07–08", "Referanslar ve belgeler",
                          f"{n} işlik referans listemiz yeniden eskiye sıralıdır; ardından yönetim sistemi belgelerimiz "
                          "ve çözüm ortaklarımız yer alır.", "proje/proje-a-4", "Proje A · Şehir 1",
                          [("referanslar-1", "Referans listesi"), ("belgeler", "Belgelerimiz ve iş ortaklarımız"),
                           ("arka-kapak", "İletişim")])

    # -------------------------------------------------------------------------------------------- plan
    def plan(self):
        ref = self.referans_sayfalari()
        P = [("kapak", self.kapak), ("icindekiler", self.icindekiler), ("hakkimizda", self.hakkimizda),
             ("rakamlar", self.rakamlar), ("hizmetler", self.hizmetler), ("muhendislik", self.muhendislik),
             ("sac-isleme", self.sac_isleme)]
        P.append(("ayrac-sistemler", self.ayrac_sistemler))
        P += [(f"s-{k}", lambda k=k: self.sistem(k)) for k in icerik.SISTEM_SIRASI]
        P.append(("ayrac-projeler", self.ayrac_projeler))
        n = 0
        for g in proje_gruplari():                       # yeniden eskiye
            if len(g) == 1:
                n += 1
                P.append((f"p-{g[0]}", lambda k=g[0], kod=f"P-{n:02d}": self.proje(k, kod)))
            else:
                a, b = g
                kodlar = (f"P-{n + 1:02d}", f"P-{n + 2:02d}")
                n += 2
                P.append((f"p-{a}", lambda a=a, b=b, kodlar=kodlar: self.proje_cift(a, b, kodlar)))
                P.append((f"p-{b}", None))               # aynı sayfada; numara paylaşır
        P.append(("ayrac-referanslar", self.ayrac_referanslar))
        for i, sut in enumerate(ref):
            P.append((f"referanslar-{i + 1}", lambda i=i, sut=sut: self.referanslar(i + 1, sut, len(ref))))
        P += [("belgeler", self.belgeler), ("arka-kapak", self.arka_kapak)]
        sayac = 0
        for kimlik, fn in P:
            if fn is not None:
                sayac += 1
            self.no[kimlik] = sayac
        self.toplam = sayac
        return [(k, fn) for k, fn in P if fn is not None]

    def uret(self, sadece=None):
        plan = self.plan()
        sayfalar = [fn() for k, fn in plan if not sadece or k in sadece]
        return belge(sayfalar)


def belge(sayfalar, baslik="Örnek Yapı — Kurumsal Katalog " + KATALOG_YILI):
    return ('<!doctype html><html lang="tr"><head><meta charset="utf-8">'
            f'<title>{e(baslik)}</title><link rel="stylesheet" href="../sablon/katalog.css"><link rel="stylesheet" href="../sablon/sayfalar.css"><link rel="stylesheet" href="../sablon/foy-tema.css"></head><body>'
            + "\n".join(sayfalar) + "</body></html>")


if __name__ == "__main__":
    k = Katalog()
    ortak.CIKTI.mkdir(parents=True, exist_ok=True)
    if "--ornek" in sys.argv:
        hedef = ortak.CIKTI / "ornek.html"
        hedef.write_text(k.uret({"kapak", "s-kenet", "p-proje-a"}), encoding="utf-8")
    else:
        hedef = ortak.CIKTI / "katalog.html"
        hedef.write_text(k.uret(), encoding="utf-8")
    ortak.yaz_json(ortak.CIKTI / "sayfa_haritasi.json", k.no)
    print(hedef, k.toplam, "sayfa")
