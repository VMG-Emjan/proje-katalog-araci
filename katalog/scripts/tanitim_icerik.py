"""Tanıtım dosyası (yatay A4) içeriği — UYDURMA ÖRNEK VERİ.

Tüm firma, proje, işveren ve rakamlar kurgudur; yalnız tanitim_uret.py'nin beklediği veri yapısını gösterir.
Görsel tanımı ("gorseller") şu biçimlerden biridir:
  "proje/proje-a-1"           → katalog için hazırlanmış mevcut görsel (gorseller/ altında)
  ("t23", sayfa)              → eski tanıtım PDF'inin o sayfasındaki görseller (büyükten küçüğe)
  ("kod", "PX24-04", [1, 6])  → envanterde projenin FİNAL adaylarından sıradaki (1'den) görseller
  ("t23", sayfa, [1])         → eski tanıtım sayfasından yalnız seçilen sıradakiler
  ("id", [envanter id, …], "not") → belirli fotoğraflar
Proje sayfaları alana göre büyükten küçüğe sıralanır; "yarim" olanlar ikişer ikişer bir sayfada.
"""

# Proje sayfası ve fotoğrafı gösterilmeyecek (yalnız listede geçecek) projelerin slug'ları
GIZLI_PROJELER = {"proje-gizli"}

KATALOG_ATIF = "Sistemlerin teknik ayrıntıları için kurumsal kataloğa bakınız."

FAALIYET = ["Sandviç panel uygulamaları", "TPO · PVC · EPDM membran", "Kenet sistemler", "Kaset sistem cephe",
            "Temel ve teras yalıtımı", "Sac işleme", "Shop drawing"]
FAALIYET_KAYNAK = "örnek"

YONETIM_SEMASI = {
    "kok": "Genel Müdür",
    "ikinci": ["Genel Koordinatör", "Genel Müdür Yardımcısı"],
    "birimler": ["Finans", "Muhasebe", "Personel Birimi", "Bilgi İşlem", "Satış ve Pazarlama", "İSG",
                 "Proje Koordinatörü", "Proje Yöneticisi", "Teknik Ofis", "Kalite Sorumlusu", "Formen"],
    "gruplar": [("İdari ve mali işler", ["Finans", "Muhasebe", "Personel Birimi", "Bilgi İşlem"]),
                ("Ticari işler", ["Satış ve Pazarlama"]),
                ("Proje ve saha", ["Proje Koordinatörü", "Proje Yöneticisi", "Teknik Ofis", "Kalite Sorumlusu", "Formen", "İSG"])],
}
SANTIYE_SEMASI = {
    "kok": ("Proje Koordinatörü", "Merkez ofis"),
    "yan": [("Teknik Ofis", "Merkez ofis"), ("İSG", "")],
    "saha": ("Şantiye Şefi", ""),
    "alt": [("Formen", ""), ("Kalite Uzmanı", "")],
}

TEDARIKCILER = [("tedarikci-a", "Tedarikçi A"), ("tedarikci-b", "Tedarikçi B"), ("tedarikci-c", "Tedarikçi C")]
TEDARIKCI_KAYNAK = "örnek"


def P(slug, baslik, isveren, yer, yil, alan, kapsam, kaynak, gorseller, durum="Tamamlandı", boy="tam", alan_notu=""):
    return dict(slug=slug, baslik=baslik, isveren=isveren, yer=yer, yil=yil, alan=alan, kapsam=kapsam, kaynak=kaynak,
                gorseller=gorseller, durum=durum, boy=boy, alan_notu=alan_notu)


PROJELER = [
    P("proje-a", "Proje A Üretim Tesisi", "Tedarikçi A", "Şehir 1", "2022", "12.000",
      ["Çatı paneli", "Cephe paneli", "Işıklık"], "örnek",
      ["proje/proje-a-1", "proje/proje-a-2", "proje/proje-a-3", "proje/proje-a-4"]),
    P("proje-b", "Proje B Depo Binası", "Tedarikçi B", "Şehir 2", "2024", "8.500",
      ["Membran çatı", "Cephe paneli"], "örnek",
      ["proje/proje-b-1", "proje/proje-b-2", "proje/proje-b-3", "proje/proje-b-4"]),
    P("proje-c", "Proje C", "Tedarikçi C", "Şehir 3", "2021", "5.000",
      ["Kenet çatı"], "örnek", ["proje/proje-c-1", "proje/proje-c-2"], boy="yarim"),
    P("proje-gizli", "Proje X", "Tedarikçi A", "Şehir 1", "2023", "4.000",
      ["Çatı paneli"], "örnek", [], boy="yarim"),
]
