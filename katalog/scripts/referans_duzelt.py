"""Referans listesi metin düzeltmeleri (örnek düzeltme kuralları; aşağıdaki adlar UYDURMADIR).
Kaynak veri (veri/katalog.json) değiştirilmez; düzeltme yalnız katalog çıktısında uygulanır.

Sıra: CIKAR (listeden çıkar) → AD (elle düzeltilmiş görünen ad; işveren eklenmez) → otomatik sadeleştirme
(genel "Çatı Cephe Kaplama İşleri" son eklerinin atılması) → uret.referans_adi (kısa ada işveren eklenir) → KISALTMA.
Aynı işin tekrarı: sadeleştirilmiş ad aynıysa yılı olmayan kayıt, yılı olan kayıt varken atılır (tekrar_ayikla).
"""
import re

# ------------------------------------------------------------------------------------------------ çıkarılanlar (ham "ad")
CIKAR = {
    # proje değil: malzeme satışı / numune / renk kodu (örnek)
    "Örnek Sarf Malzeme", "Örnek Numune", "Örnek Sac Ral 9002",
    # yılı olan kaydın yılsız tekrarı (örnek)
    "Proje A Çatı Cephe Kaplama İşleri",
}

# ------------------------------------------------------------------------------------------------ elle düzeltilen adlar
AD = {
    "Proje B Depo Binası Çatı Cephe Kaplama İşleri": "Tedarikçi B – Proje B Depo Binası",
    "Proje C Atolye": "Tedarikçi C – Proje C Atölyesi",
}

# ------------------------------------------------------------------------------------------------ otomatik düzeltmeler
# genel son ek: "… – Çatı ve Cephe Kaplama İşleri", "… Cephe Çatı Kaplama İşi" (liste zaten çatı-cephe işleri)
SONEK = re.compile(r"[\s–-]*\b(Çatı[\s-]*(ve\s+)?Cephe|Cephe[\s-]*(ve\s+)?Çatı)(\s+Kaplama)?(\s+(İşleri|İşi))?\s*$")
ISI_SONEK = re.compile(r"\s+(Yapım\s+)?(İşleri|İşi)$")
KAPLAMA = re.compile(r"\b(Çatı|Cephe|Trapez) Kaplama$")

KISALTMA = [
    (r"\bA\.?\s?Ş\b\.?", "A.Ş."), (r"\bAŞ\b\.?", "A.Ş."), (r"\bAş\b\.?", "A.Ş."),
    (r"\bAvm\b", "AVM"),
    (r"\bSandivi?ç\b", "Sandviç"), (r"\bLabarator\b", "Laboratuvar"),
    (r"\s{2,}", " "),
]
KISALTMA = [(re.compile(a), b) for a, b in KISALTMA]


def anahtar(r):
    return f'{r["ad"]}|{r.get("isveren") or ""}'


def cikar_mi(r):
    return r["ad"] in CIKAR or anahtar(r) in CIKAR


# elle girilen alan (m²): kaynak kayıtta boş, öne çıkan projelerdeki değerle aynı (örnek)
M2 = {
    "Proje A Üretim Tesisi": "12.000",
}


def m2(r):
    return r["m2"] or M2.get(anahtar(r)) or M2.get(r["ad"], "")


def elle(r):
    """Elle düzeltilmiş ad varsa onu döndürür (işveren eklenmez), yoksa None."""
    return AD.get(anahtar(r)) or AD.get(r["ad"])


def sadelestir(ad):
    yeni = SONEK.sub("", ad).strip(" –-")
    if len(yeni) >= 6:
        ad = yeni
    ad = ISI_SONEK.sub("", ad)
    ad = KAPLAMA.sub(lambda m: f"{m[1]} Kaplaması", ad)
    return ad.strip(" –-,")


def kisalt(metin):
    for desen, yerine in KISALTMA:
        metin = desen.sub(yerine, metin)
    return metin.strip()


ALFABE = "0123456789abcçdefgğhıijklmnoöpqrsştuüvwxyz"
KUCUK = str.maketrans({"I": "ı", "İ": "i"})


def tr_sira(ad):
    """Türkçe alfabetik sıralama anahtarı (Ç, Ğ, I, İ, Ö, Ş, Ü kendi yerinde; casefold Ç/Ş'yi z'den sonraya atıyordu)."""
    s = ad.translate(KUCUK).lower()
    return [ALFABE.index(c) if c in ALFABE else -1 for c in s if c in ALFABE or c == " "]


def tekrar_anahtari(ad):
    return re.sub(r"[\W_]+", "", ad.casefold())


def tekrar_ayikla(kayitlar):
    """kayitlar: [(taban_ad, r, gorunen_ad)]. Aynı taban adda yılı olan kayıt varken yılsızlar atılır;
    yılsızların kendi arasındaki tekrarlarından ilki kalır; yılı olan kayıtlar (farklı yıl/m²) korunur."""
    gruplar = {}
    for k in kayitlar:
        gruplar.setdefault(tekrar_anahtari(k[0]), []).append(k)
    kalan, atilan = [], []
    for g in gruplar.values():
        yilli = [k for k in g if k[1]["yil"]]
        yilsiz = [k for k in g if not k[1]["yil"]]
        if yilli:
            gorulen = set()
            for k in yilli:
                imza = (k[1]["yil"], k[1]["m2"], k[2])
                (atilan if imza in gorulen else kalan).append(k)
                gorulen.add(imza)
            atilan += yilsiz
        else:
            kalan.append(yilsiz[0])
            atilan += yilsiz[1:]
    return kalan, atilan
