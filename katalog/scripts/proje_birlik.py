"""Proje verisinin ortak düzeltme katmanı — UYDURMA ÖRNEK VERİ.

Amaç: tanıtımın proje listesi (eski tanıtım tablosu, T23) ile katalog referans listesi (web verisi, WEB) aynı işi
farklı ad / m² / yılla gösterebilir. Bu modül tek doğruluk kaynağıdır: tanıtım listesi, tanıtım proje sayfaları ve
katalog referans listesi buradan beslenir. Aşağıdaki tüm adlar ve rakamlar kurgudur.
"""

# T23 liste satırı (ham ad) → aynı işin katalog referans listesinde görünen adı (WEB kaydı). Yıl WEB'den, m² T23'ten birleşir.
ESLESME = {
    "Tedarikçi A – Proje A Üretim Tesisi Projesi": "Tedarikçi A – Proje A",
    "Tedarikçi C – Proje C": "Tedarikçi C – Proje C",
}

# WEB eşi olmayan T23 satırlarının yılı: (yıl, kaynak)
YIL = {
    "Tedarikçi C – Proje C": ("2021", "KOD PX21-0001"),
}

# m² düzeltmeleri — anahtar: T23 ham adı ya da WEB ham adı; değer: (m², kaynak, açıklama)
ALAN = {
    "Tedarikçi A – Proje A Üretim Tesisi Projesi": ("12.000", "örnek künye", "listede farklı değer vardı (örnek)"),
}

# Görünen ad düzeltmeleri (T23 ham adı → ad) ve kapsam düzeltmeleri (WEB ham adı → kapsam)
AD = {
    "Tedarikci C – Proje C": "Tedarikçi C – Proje C",   # örnek yazım düzeltmesi
}
KAPSAM = {}

# Listede bir kez görünmesi gereken işlerin fazladan WEB kayıtları (ham ad)
TEKRAR = {"Proje A (tekrar kaydı)"}

KAPSAM_ORNEK = "Çatı ve cephe sandviç panel + Shop drawing + Yağmur olukları"


def _y(kod, il, ad, kapsam, m2, yil, dayanak):
    return {"kod": kod, "il": il, "ad": ad, "kapsam": kapsam, "m2": m2, "yil": yil, "kaynak": f"ARŞİV {kod}: {dayanak}"}


# Arşivden elle onaylanıp eklenen yeni işler
YENI = [
    _y("PX26-01", "Şehir 2", "Tedarikçi B – Proje Y Lojistik Deposu", KAPSAM_ORNEK, "6.500", "2026", "örnek sözleşme keşfi"),
    _y("PX26-02", "Şehir 3", "Tedarikçi C – Proje Z Atölye Binası", "Membran çatı + cephe paneli", "3.200", "2026", "örnek hakediş"),
]

# Tanıtım proje sayfası (slug) → proje listesindeki satırın adı. Sayfa ile liste aynı m²'yi göstermelidir.
SAYFA_SATIR = {
    "proje-a": "Tedarikçi A – Proje A",
    "proje-b": "Tedarikçi B – Proje B Depo Binası",
    "proje-c": "Tedarikçi C – Proje C",
}

# Liste satırı aranmayan sayfalar
SAYFA_LISTE_DISI = set()


def t23_anahtar(s):
    """Aynı adla iki satır varsa il ile ayrılır."""
    return f'{s["ad"]}|{s["il"]}' if f'{s["ad"]}|{s["il"]}' in YIL or f'{s["ad"]}|{s["il"]}' in ALAN else s["ad"]
