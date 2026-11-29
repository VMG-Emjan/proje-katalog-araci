"""tanitim_icerik.PROJELER'deki görsel tanımlarını çözer:
veri/tanitim_gorsel_secimi.json (gorsel_hazirla girdisi) + veri/tanitim_gorseller.json (proje → görsel anahtarları).
T23 xref'leri daha önce çözülmüşse (secim dosyasında kayıtlıysa) oradan alınır; sunucudaki PDF yalnız yeni sayfa için açılır.
Kaydı değişen anahtarların görseli yeniden üretilir."""
import pymupdf

import gorsel_hazirla
import ortak
import tanitim_icerik

EN_FAZLA = 4
SECIM = ortak.VERI / "tanitim_gorsel_secimi.json"


def t23_xrefleri(sayfa):
    """T23 yüksek çözünürlüklü sürümün sayfasındaki görseller, alana göre büyükten küçüğe (tekrarsız)."""
    d = pymupdf.open(ortak.TANITIM_2023_HQ)
    goruldu, sonuc = set(), []
    for im in d[sayfa - 1].get_images(full=True):
        if im[0] not in goruldu and im[2] * im[3] > 150_000:
            goruldu.add(im[0])
            sonuc.append((im[2] * im[3], im[0]))
    return [x for _, x in sorted(sonuc, reverse=True)]


def onceki_t23(eski, slug, sayfa):
    """Önceki çözümde bu proje için kayıtlı T23 kayıtları (anahtar sırasıyla); yoksa None."""
    on = f"tanitim/{slug}-"
    ks = sorted((k for k, v in eski.items() if k.startswith(on) and k[len(on):].isdigit()
                 and v.get("pdf") == "tanitim" and v.get("sayfa") == sayfa), key=lambda k: int(k[len(on):]))
    return [eski[k] for k in ks] or None


def coz(eski=None):
    eski = eski or {}
    secim, harita = {}, {}
    for p in tanitim_icerik.PROJELER:
        anahtarlar = []
        for g in p["gorseller"]:
            if isinstance(g, str):
                anahtarlar.append(g)
                continue
            if g[0] == "t23":
                kayitlar = onceki_t23(eski, p["slug"], g[1])
                if kayitlar is not None and len(g) > 2 and len(kayitlar) != len(g[2]):
                    # önbellek doğal sırada (büyükten küçüğe) ve seçimden uzun → elle sıra / alt küme önbelleğe uygulanır
                    kayitlar = [kayitlar[i - 1] for i in g[2]] if max(g[2]) <= len(kayitlar) else None
                # not: önbellek seçimle aynı uzunluktaysa zaten seçilmiş sayılır; elle sırayı değiştirirseniz projenin anahtarlarını secim dosyasından silin
                if kayitlar is None:
                    xs = t23_xrefleri(g[1])
                    if len(g) > 2:                               # elle sıra: ("t23", sayfa, [3, 2, 4]) → büyükten küçüğe listedeki sıralar
                        xs = [xs[i - 1] for i in g[2]]
                    kayitlar = [{"pdf": "tanitim", "sayfa": g[1], "xref": x, "not": f"T23 s.{g[1]}"} for x in xs]
            elif g[0] == "id":                                   # ("id", [envanter id | {"id":…, "kirp":[…]}], "not")
                kayitlar = [dict(x) if isinstance(x, dict) else {"id": x} for x in g[1]]
                for k in kayitlar:
                    k.setdefault("not", g[2] if len(g) > 2 else "")
            else:
                aday = ortak.adaylar(g[1])
                kayitlar = [{"id": aday[i - 1]["id"], "not": g[1]} for i in g[2]]
            for k in kayitlar:
                a = f"tanitim/{p['slug']}-{len([x for x in anahtarlar if x.startswith('tanitim/')]) + 1}"
                secim[a] = k
                anahtarlar.append(a)
        harita[p["slug"]] = anahtarlar[:EN_FAZLA]
    # ana görseli -1 ile bitmeyen projelerde (katalog görseli başta) boyut kuralı zaten uygundur
    secim = {k: v for k, v in secim.items() if k in sum(harita.values(), [])}
    ortak.yaz_json(SECIM, secim)
    ortak.yaz_json(ortak.VERI / "tanitim_gorseller.json", harita)
    return harita, secim


if __name__ == "__main__":
    eski = ortak.oku_json(SECIM) if SECIM.exists() else {}
    h, secim = coz(eski)
    degisen = {k for k, v in secim.items() if eski.get(k) != v}
    print(len(h), "proje,", sum(len(v) for v in h.values()), "görsel;", len(degisen), "kayıt değişti")
    gorsel_hazirla.hazirla(degisen or None, "tanitim_gorsel_secimi.json", "tanitim_gorsel_listesi.csv")
