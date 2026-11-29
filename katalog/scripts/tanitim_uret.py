"""Tanıtım dosyası (yatay A4) HTML'ini üretir: cikti/tanitim.html + cikti/tanitim_sayfa_haritasi.json.
Kimlik ve bileşenler katalogla ortaktır (katalog.css); yatay düzen tanitim.css'tedir.
"""
import math
import re
import sys

import segno

import alt_bilgi
import cizimler
import icerik
import ortak
import proje_birlik as PB
import referans_duzelt as rd
import tanitim_icerik as T
from uret import (G, KATALOG_YILI, SOSYAL_SIMGE, Katalog, cati_blok, e, figur, gorsel, mozaik, olcu, sistem_satiri,
                  sosyal_hesap, yeniden_eskiye,
                  etiket as _etiket)

BOLUMLER = {
    "kurumsal": ("01", "Kurumsal"),
    "organizasyon": ("02", "Organizasyon"),
    "liste": ("03", "Proje listesi"),
    "projeler": ("04", "Projelerimiz"),
    "ortaklar": ("05", "Tedarikçiler ve belgeler"),
}


def ust(bolum):
    # sağda yalnız bölüm (revize 2026-11-13, katalogla aynı)
    no, ad = BOLUMLER[bolum]
    return (f'<header class="ust"><span class="marka-sol">Örnek Yapı</span>'
            f'<span class="marka">{no} · {e(ad)}</span></header>')


def yabanci(html):
    """Büyük harfe çevrilen satırlarda yabancı terimler Türkçe büyütülmesin (DRAWİNG → DRAWING)."""
    for ad in ("Shop drawing", "shop drawing"):
        html = html.replace(ad, f'<span lang="en">{ad}</span>')
    return html


def etiket(bolum):
    return _etiket(bolum, BOLUMLER)


class Tanitim:
    # proje listesi: tarayıcıda ölçülen satır yükseklikleri (mm) ve kullanılabilir tablo yüksekliği
    # (2026-10-07, Calibri + ferah satırlar: tek satır 6,69 / iki satır 9,44 mm; tbody üstü 53,6 / 25,6 mm, logo üstü 191,6 mm)
    SATIR_MM, EK_SATIR_MM = 6.7, 2.75
    SAYFA_MM, ILK_SAYFA_MM = 160, 132
    HARF_KAPSAM, HARF_AD = 80, 64

    def __init__(self):
        self.firma = ortak.oku_json(ortak.FIRMA_JSON)["firma"]
        self.veri = ortak.oku_json(ortak.VERI / "katalog.json")
        self.gorseller = ortak.oku_json(ortak.VERI / "tanitim_gorseller.json")
        self.projeler = {p["slug"]: p for p in T.PROJELER}
        self.no, self.toplam = {}, 0

    def antet(self, kimlik, baslik, bolum):
        # sayfa altı (2026-10): iki çizgi ortada renkli logo işaretine dönüşür (alt_bilgi.py)
        return (f'<footer class="antet logo-cizgi">{alt_bilgi.antet_svg()}<span>Örnek Yapı · {yabanci(e(baslik))}</span>'
                f'<b>{self.no[kimlik]}</b></footer>')   # sayfa no yalnız sayı (revize 2026-11-13)

    # -------------------------------------------------------------------------------------------- kurumsal
    def kapak(self):
        """Sade kapak (revize 2026-11-13, katalog kapağıyla aynı dil): solda beyaz alanda orijinal sloganlı logo ve altında koyu
        blokta başlık, sağda tam yükseklik proje fotoğrafı. Tek etiket; adres, telefon, rakam şeridi yok."""
        f = self.firma
        # revize 2026-11-24: katalog kapağıyla aynı dil (kalın slogan, foto üstü altyazı, çatı motifli koyu blok)
        govde = (f'<div class="k-ust"><img class="logo" src="{G}logo/logo-yatay-slogan-kalin.svg" alt="Örnek Yapı · Çatı ve cephe sistemleri">'
                 f'<span class="k-yil">Tanıtım dosyası<b>{KATALOG_YILI}</b></span></div>'
                 f'<figure class="foto"><img src="{gorsel("proje/kapak-dron")}" alt="Proje A, havadan görünüm"></figure>'
                 + cati_blok(f'<h1>Çatı ve Cephe Sistemleri</h1>'
                             f'<p class="slogan">{e(f["slogan"])}</p>' + sistem_satiri(), "k-cati"))
        return f'<section class="sayfa yatay kapak3 t-kapak3" id="kapak">{govde}</section>'

    def hakkimizda(self):
        h = icerik.HAKKIMIZDA
        ilkeler = "".join(f'<div><b>{e(a)}</b><span>{e(b)}</span></div>' for a, b in h["ilkeler"])
        govde = ('<div class="ic">' + ust("kurumsal") +
                 '<div class="t-hakkimizda">'
                 f'<div class="metin">' + etiket("kurumsal") + f'<h2>{e(h["baslik"])}</h2>'
                 f'<p class="alt-baslik">{e(h["alt_baslik"])}</p><p class="giris">{e(h["giris"])}</p>'
                 + "".join(f"<p>{e(p)}</p>" for p in h["metin"]) +
                 f'<div class="ilkeler">{ilkeler}</div></div>'
                 f'{figur("genel/hakkimizda", "Proje B · 2024", "01")}</div>'
                 '</div>' + self.antet("hakkimizda", "Hakkımızda", "kurumsal"))
        return f'<section class="sayfa yatay" id="hakkimizda">{govde}</section>'

    def faaliyet(self):
        s = self.veri["sayimlar"]
        rakam = "".join(f'<div><div class="sayi">{e(f"{r["deger"]:,}".replace(",", "."))}<em>{e(r["ek"])}</em></div>'
                        f'<div class="etiket">{e(r["etiket"])}</div></div>' for r in self.veri["rakamlar"])
        alan = "".join(f'<div><b>{i + 1:02d}</b>{e(a)}</div>' for i, a in enumerate(T.FAALIYET))
        # vizyon / misyon katalogdaki uzun hâliyle (revize 2026-11-13)
        vm = lambda baslik, ps: f'<div class="vm"><span class="kod">{baslik}</span>' + "".join(f"<p>{e(x)}</p>" for x in ps) + "</div>"
        govde = ('<div class="ic">' + ust("kurumsal") +
                 '<div class="t-faaliyet"><div>' +
                 etiket("kurumsal") + '<h2>Faaliyet alanlarımız</h2>'
                 f'<div class="buyuk-rakamlar">{rakam}</div>'
                 f'<div class="vm-ikili uzun">{vm("Vizyonumuz", icerik.VIZYON_UZUN)}{vm("Misyonumuz", icerik.MISYON_UZUN)}</div>'
                 # toplam iş / il / işveren sayıları tanıtımda yazılmaz (2026-10-06)
                 f'<p class="dipnot">{e(T.KATALOG_ATIF)}</p></div>'
                 f'<div><div class="blok-baslik">Hizmet ve uygulama alanları</div><div class="faaliyet-izgara">{alan}</div>'
                 # şematik kesit çizimi kaldırıldı (kullanıcı, 2026-11-13: istenmedi); yerinde proje fotoğrafı
                 + figur("proje/proje-a-1", "Proje A · Şehir 1", sinif="faaliyet-foto") + '</div>'
                 '</div></div>' + self.antet("faaliyet", "Faaliyet alanlarımız", "kurumsal"))
        return f'<section class="sayfa yatay" id="faaliyet">{govde}</section>'

    # -------------------------------------------------------------------------------------------- organizasyon
    @staticmethod
    def kutu(ad, alt="", sinif=""):
        return f'<div class="kutu {sinif}"><b>{e(ad)}</b>{f"<small>{e(alt)}</small>" if alt else ""}</div>'

    def yonetim_semasi(self):
        y = T.YONETIM_SEMASI
        gruplar = "".join(f'<div class="dal"><div class="grup-ad">{e(g)}</div>' + "".join(self.kutu(b, sinif="kucuk") for b in bs) + "</div>"
                          for g, bs in y["gruplar"])
        govde = ('<div class="ic">' + ust("organizasyon") +
                 '<div class="bas">' + etiket("organizasyon") + '<h2>Yönetim şeması</h2></div>'
                 '<div class="org">'
                 f'<div class="kat">{self.kutu(y["kok"], sinif="ana")}</div>'
                 f'<div class="kat iki">{"".join(self.kutu(k) for k in y["ikinci"])}</div>'
                 f'<div class="kat dallar">{gruplar}</div></div>'
                 '</div>' + self.antet("yonetim", "Yönetim şeması", "organizasyon"))
        return f'<section class="sayfa yatay org-sayfa" id="yonetim">{govde}</section>'

    def santiye_semasi(self):
        s = T.SANTIYE_SEMASI
        govde = ('<div class="ic">' + ust("organizasyon") +
                 '<div class="bas">' + etiket("organizasyon") + '<h2>Şantiye yönetim şeması</h2></div>'
                 '<div class="org santiye">'
                 f'<div class="kat yanli"><div class="yan-sol"></div>{self.kutu(*s["kok"], sinif="ana")}'
                 f'<div class="yan-sag">{"".join(self.kutu(*k, sinif="kucuk") for k in s["yan"])}</div></div>'
                 f'<div class="kat">{self.kutu(*s["saha"])}</div>'
                 f'<div class="kat iki">{"".join(self.kutu(*k) for k in s["alt"])}</div></div>'
                 '<p class="dipnot org-not">Merkez ofis birimleri (proje koordinasyonu ve teknik ofis) şantiyeyi projelendirme, '
                 'shop drawing ve malzeme planlamasıyla destekler; saha ekibi şantiye şefine bağlı çalışır.</p>'
                 '</div>' + self.antet("santiye", "Şantiye yönetim şeması", "organizasyon"))
        return f'<section class="sayfa yatay org-sayfa" id="santiye">{govde}</section>'

    # -------------------------------------------------------------------------------------------- proje listesi
    def liste_satirlari(self):
        """Proje listesi (≥ ESIK m²). 2026-11-13: T23 satırları ile WEB kayıtları proje_birlik üzerinden birleşir —
        aynı iş bir kez, yılıyla ve tek m² değeriyle; sunucudan çıkarılan 2025–2026 işleri eklenir."""
        ESIK = 3000
        sayi = lambda m: int((m or "0").split(",")[0].replace(".", "") or 0)
        kat = Katalog()
        web = {ad: r for ad, r, _ in kat.referans_kayitlari()}                      # katalogda görünen ad → kayıt
        eksik = [h for h in PB.ESLESME.values() if h not in web]
        assert not eksik, f"proje_birlik.ESLESME hedefi katalog listesinde yok: {eksik}"
        web_adi = lambda r: rd.kisalt(rd.elle(r) or (r["ad"] if r["isveren"].split(" ")[0].lower() in r["ad"].lower()
                                                     else f'{r["isveren"].split(" ")[0]} – {r["ad"]}'))
        web_m2 = lambda r: PB.ALAN.get(r["ad"], (r["m2"],))[0]
        web_olur = lambda r: bool(web_m2(r)) and sayi(web_m2(r)) >= ESIK   # tüm yıllar (2026-11-13: "bütün projeler") and r["ad"] not in PB.TEKRAR
        satir = []
        for s in self.veri["t23_liste"]:
            if not s["m2"]:
                continue
            anahtar = PB.t23_anahtar(s)
            w = web.get(PB.ESLESME.get(s["ad"]))
            if w and web_olur(w):
                continue                                                           # aynı iş WEB kaydıyla (yıl + kesin m²) listede
            yil = str(w["yil"]) if w and w.get("yil") else PB.YIL.get(anahtar, ("",))[0]
            m2 = PB.ALAN.get(anahtar, (s["m2"],))[0]
            satir.append({"il": s["il"], "ad": rd.kisalt(PB.AD.get(anahtar, s["ad"])), "kapsam": s["kapsam"], "m2": m2, "yil": yil})
        for r in self.veri["referanslar"]:
            if web_olur(r):
                # katalog referans listesiyle aynı düzeltmeler (revize 2026-11-13): elle ad → yoksa işveren öneki; kısaltmalar
                satir.append({"il": r["il"], "ad": web_adi(r), "kapsam": PB.KAPSAM.get(r["ad"], r["kapsam"]),
                              "m2": web_m2(r).split(",")[0], "yil": PB.YIL.get(r["ad"], (str(r["yil"] or ""),))[0]})
        for y in PB.YENI:
            if sayi(y["m2"]) >= ESIK:
                satir.append({k: y[k] for k in ("il", "ad", "kapsam", "m2", "yil")})
        # yeniden eskiye (kullanıcı, 2026-11-13); aralıklı yılda ("2025–2026") son yıl; aynı yılda alan büyük önce; yılsızlar sonda
        son_yil = lambda s: int(re.findall(r"\d{4}", s["yil"])[-1]) if s["yil"] else 0
        satir.sort(key=lambda s: (-son_yil(s), -sayi(s["m2"]), s["ad"]))
        return satir

    def liste_sayfalari(self):
        yuk = lambda s: self.SATIR_MM + self.EK_SATIR_MM * (max(1, math.ceil(len(s["kapsam"]) / self.HARF_KAPSAM),
                                                                math.ceil(len(s["ad"]) / self.HARF_AD)) - 1)
        satirlar = self.liste_satirlari()

        def bol(sinir):
            sayfalar, sayfa, kalan = [], [], min(self.ILK_SAYFA_MM, sinir)
            for s in satirlar:
                if yuk(s) > kalan:
                    sayfalar.append(sayfa)
                    sayfa, kalan = [], sinir
                sayfa.append(s)
                kalan -= yuk(s)
            return sayfalar + [sayfa]

        # sayfa sayısı artmadan sınırı daralt: satırlar sayfalara dengeli dağılır, son sayfa yarım kalmaz
        n, sinir = len(bol(self.SAYFA_MM)), self.SAYFA_MM
        while sinir > 40 and len(bol(sinir - 1)) == n:
            sinir -= 1
        return bol(sinir)

    def liste(self, no, satirlar, toplam_sayfa, sira0):
        kimlik = f"liste-{no}"
        tr = "".join(f'<tr><td class="sira">{sira0 + i + 1:03d}</td><td class="il">{e(s["il"])}</td><td>{e(s["ad"])}</td>'
                     f'<td class="kapsam">{e(s["kapsam"])}</td><td class="yil">{e(s["yil"] or "")}</td>'
                     f'<td class="sayi"><b>{e(s["m2"])}</b><small>m²</small></td></tr>' for i, s in enumerate(satirlar))
        bas = ('<div class="bas">' + etiket("liste") + '<h2>Projelerimizden bazıları</h2>'
               '<p class="alt-baslik">Yeniden eskiye</p></div>'
               if no == 1 else "")
        govde = ('<div class="ic">' + ust("liste") + bas +
                 '<table class="liste t-liste"><thead><tr><th class="sira">No</th><th>İl</th><th>İşveren – proje</th><th>İşin kapsamı</th>'
                 f'<th class="yil">Yıl</th><th class="sayi"><span>Alan</span></th></tr></thead><tbody>{tr}</tbody></table></div>'
                 + self.antet(kimlik, "Proje listesi", "liste"))
        return f'<section class="sayfa yatay t-liste-sayfa" id="{kimlik}">{govde}</section>'

    # -------------------------------------------------------------------------------------------- proje sayfaları
    def kunye(self, p, kod):
        satirlar = [("İşveren", p["isveren"]), ("Yer", p["yer"])]
        if p["yil"]:
            satirlar.append(("Yıl", p["yil"]))
        if p["durum"]:
            satirlar.append(("Durum", p["durum"]))
        return Katalog.kunye("Proje bilgileri", satirlar)

    def alan(self, p):
        if not p["alan"]:
            return ""
        notu = f'<span class="alan-notu">{e(p["alan_notu"])}</span>' if p["alan_notu"] else ""
        return f'<div class="etiket">Uygulama alanı</div><div class="buyuk-sayi">{e(p["alan"])}<small>m²</small></div>{notu}'

    def proje(self, slug, kod):
        p = self.projeler[slug]
        g = self.gorseller[slug]
        kucuk = "".join(figur(a) for a in g[1:4])
        govde = ('<div class="ic">' + ust("projeler") +
                 '<div class="t-proje">'
                 f'<div class="bilgi">{etiket("projeler")}<h2>{e(p["baslik"])}</h2>'
                 f'<p class="isveren">{e(p["isveren"])}</p>{self.alan(p)}{self.kunye(p, kod)}'
                 f'<div class="etiket kapsam-bas">İşin kapsamı</div><div class="etiketler">'
                 + "".join(f"<span>{yabanci(e(k))}</span>" for k in p["kapsam"]) + '</div></div>'
                 f'<div class="fotolar n{min(len(g), 4)}">{figur(g[0])}{kucuk}</div>'
                 '</div></div>' + self.antet(f"p-{slug}", p["baslik"], "projeler"))
        return f'<section class="sayfa yatay" id="p-{slug}">{govde}</section>'

    def proje_cift(self, a, b, kodlar):
        def blok(slug, kod):
            p = self.projeler[slug]
            g = self.gorseller[slug]
            meta = " · ".join(x for x in (p["isveren"], p["yer"], p["yil"]) if x)
            alan = f'<span class="alan">{e(p["alan"])}<small>m²</small></span>' if p["alan"] else ""
            return (f'<div class="yarim" id="p-{slug}"><div class="yarim-foto">{"".join(figur(x) for x in g[:2])}</div>'
                    f'<div class="yarim-metin"><div><h3>{e(p["baslik"])}</h3>'
                    f'<p class="meta">{e(meta)}</p></div>{alan}'
                    f'<div class="etiketler">' + "".join(f"<span>{e(k)}</span>" for k in p["kapsam"]) + '</div></div></div>')
        govde = ('<div class="ic">' + ust("projeler") + f'<div class="t-cift">{blok(a, kodlar[0])}{blok(b, kodlar[1])}</div></div>'
                 + self.antet(f"p-{a}", f'{self.projeler[a]["baslik"]} · {self.projeler[b]["baslik"]}', "projeler"))
        return f'<section class="sayfa yatay">{govde}</section>'

    # -------------------------------------------------------------------------------------------- ortaklar, belgeler, arka kapak
    def tedarikciler(self):
        izgara = "".join(f'<div class="logo-hucre"><img src="{G}tanitim/logo/{a}.png" alt="{e(ad)}"><span lang="en">{e(ad)}</span></div>'
                         for a, ad in T.TEDARIKCILER)
        govde = ('<div class="ic">' + ust("ortaklar") +
                 '<div class="bas">' + etiket("ortaklar") + '<h2>Tedarikçilerimiz ve çözüm ortaklarımız</h2>'
                 '<p class="alt-baslik">Uyguladığımız sistemlerde birlikte çalıştığımız üretici ve tedarikçiler</p></div>'
                 f'<div class="logo-izgara">{izgara}</div></div>' + self.antet("tedarikciler", "Tedarikçiler", "ortaklar"))
        return f'<section class="sayfa yatay" id="tedarikciler">{govde}</section>'

    def belgeler(self):
        iso = [("iso-9001", "ISO 9001:2015", "Kalite yönetim sistemi"), ("iso-14001", "ISO 14001:2015", "Çevre yönetim sistemi"),
               ("iso-45001", "ISO 45001:2018", "İş sağlığı ve güvenliği"), ("iso-10002", "ISO 10002:2018", "Müşteri memnuniyeti")]
        belge = "".join(f'<figure class="belge"><img src="{G}belge/{a}.jpg" alt="{e(b)}"><figcaption><b>{e(b)}</b>{e(c)}</figcaption></figure>'
                        for a, b, c in iso)
        govde = ('<div class="ic">' + ust("ortaklar") +
                 '<div class="bas">' + etiket("ortaklar") + '<h2>Belgelerimiz</h2>'
                 f'<p class="alt-baslik">Yönetim sistemi belgelerimiz {KATALOG_YILI} yılı için geçerlidir.</p></div>'
                 f'<div class="belgeler-dizi">{belge}</div></div>' + self.antet("belgeler", "Belgelerimiz", "ortaklar"))
        return f'<section class="sayfa yatay t-belgeler" id="belgeler">{govde}</section>'

    def arka_kapak(self):
        """Açık zeminli arka kapak (revize 2026-11-13, katalogla aynı dil): orijinal dikey sloganlı logo, okunaklı teknik çizim,
        iletişim + simge ve hesap adıyla sosyal medya, QR. Kırmızı blok ve © satırı yok."""
        f = self.firma
        qr = segno.make("https://www.example.com", error="m").svg_inline(scale=4, dark="#0E0E0E", light="#ffffff", border=0)
        sosyal = "".join(f'<a href="{e(s["url"])}">{SOSYAL_SIMGE[s["ad"]]}<span>{e(sosyal_hesap(s["ad"], s["url"]))}</span></a>'
                         for s in f["sosyal"])
        # zemin çizimi kaldırıldı (kullanıcı, 2026-11-13)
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
        return f'<section class="sayfa yatay arka-k arka-k3 t-arka2 t-arka3" id="arka-kapak">{govde}</section>'

    # -------------------------------------------------------------------------------------------- plan
    def plan(self):
        P = [("kapak", self.kapak), ("hakkimizda", self.hakkimizda), ("faaliyet", self.faaliyet),
             ("yonetim", self.yonetim_semasi), ("santiye", self.santiye_semasi)]
        ls = self.liste_sayfalari()
        sira = 0
        for i, sat in enumerate(ls):
            P.append((f"liste-{i + 1}", lambda i=i, sat=sat, s0=sira: self.liste(i + 1, sat, len(ls), s0)))
            sira += len(sat)
        # projelerimiz: yeniden eskiye (kullanıcı, 2026-10-07; kural uret.yeniden_eskiye). Yılı bilinmeyenler (hepsi T23'ten) sonda.
        # (2026-11-13) gizli projeler dışındaki tüm projeler tam sayfa, yeniden eskiye
        secili = [p for p in T.PROJELER if p["slug"] not in T.GIZLI_PROJELER]   # gizli projeler gösterilmez (2026-11-13)
        gruplar = yeniden_eskiye([(p["slug"], p["yil"], p["alan"], False) for p in secili])
        n = 0
        for grup in gruplar:
            if len(grup) == 1:
                n += 1
                P.append((f"p-{grup[0]}", lambda s=grup[0], k=f"P-{n:02d}": self.proje(s, k)))
            else:
                a, b = grup
                kod = (f"P-{n + 1:02d}", f"P-{n + 2:02d}")
                n += 2
                P.append((f"p-{a}", lambda a=a, b=b, k=kod: self.proje_cift(a, b, k)))
                P.append((f"p-{b}", None))
        P += [("tedarikciler", self.tedarikciler), ("belgeler", self.belgeler), ("arka-kapak", self.arka_kapak)]
        say = 0
        for k, fn in P:
            if fn is not None:
                say += 1
            self.no[k] = say
        self.toplam = say
        self.proje_sirasi = [s for grup in gruplar for s in grup]
        return [(k, fn) for k, fn in P if fn is not None]

    def uret(self, sadece=None):
        sayfalar = [fn() for k, fn in self.plan() if not sadece or k in sadece]
        return ('<!doctype html><html lang="tr"><head><meta charset="utf-8">'
                f'<title>Örnek Yapı — Tanıtım Dosyası {KATALOG_YILI}</title>'
                '<link rel="stylesheet" href="../sablon/katalog.css"><link rel="stylesheet" href="../sablon/sayfalar.css">'
                '<link rel="stylesheet" href="../sablon/tanitim.css"><link rel="stylesheet" href="../sablon/foy-tema.css"></head><body>' + "\n".join(sayfalar) + "</body></html>")


if __name__ == "__main__":
    t = Tanitim()
    ortak.CIKTI.mkdir(parents=True, exist_ok=True)
    sadece = set(a for a in sys.argv[1:] if not a.startswith("--")) or None
    hedef = ortak.CIKTI / "tanitim.html"
    hedef.write_text(t.uret(sadece), encoding="utf-8")
    ortak.yaz_json(ortak.CIKTI / "tanitim_sayfa_haritasi.json", {"no": t.no, "projeler": t.proje_sirasi})
    print(hedef, t.toplam, "sayfa")
    # proje sayfası ↔ proje listesi aynı m² ve yılı göstermeli (proje_birlik.SAYFA_SATIR)
    liste = t.liste_satirlari()
    for slug in t.proje_sirasi:
        if slug in PB.SAYFA_LISTE_DISI:
            continue
        p = t.projeler[slug]
        adaylar = [s for s in liste if s["ad"] == rd.kisalt(PB.SAYFA_SATIR.get(slug, ""))]
        if not adaylar:
            print("UYARI: proje sayfasının liste satırı bulunamadı:", slug)
        elif not any(s["m2"] == p["alan"] and (s["yil"] or "") == (p["yil"] or "") for s in adaylar):
            s = adaylar[0]
            print(f'UYUŞMAZLIK: {slug} sayfa {p["alan"]} / {p["yil"]} ↔ liste {s["m2"]} / {s["yil"]}')
