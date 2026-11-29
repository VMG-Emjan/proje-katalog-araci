"""Katalogun editoryal içeriği — UYDURMA ÖRNEK VERİ.

Bu dosyadaki tüm firma, proje, işveren, yer ve rakamlar kurgudur; yalnız katalog üreticisinin (uret.py, tanitim_uret.py)
beklediği veri yapısını göstermek için konmuştur. Gerçek kullanımda bu dosya kendi içeriğinizle doldurulur.

Kural: rakam, isim, m², yıl yalnızca belirtilen kaynaktan gelir.
Kaynak kısaltmaları (örnek):
  WEB  = firma web sitesinin dışa aktarılmış verisi (firma.json)
  T23  = eski tanıtım dosyası (sayfa no ile)
  K15  = eski katalog (sayfa no ile)
  KOD  = proje kodundaki yıl (PX18-… → 2018); başka kaynakta yıl yoksa kullanılır
Proje satırı: (işveren – proje, il, yıl, m², kaynak)
"""

BOLUMLER = {
    "kurumsal": ("01", "Kurumsal"),
    "muhendislik": ("02", "Mühendislik ve üretim"),
    "cati": ("03", "Çatı sistemleri"),
    "cephe": ("04", "Cephe sistemleri"),
    "yalitim": ("05", "Yalıtım"),
    "projeler": ("06", "Öne çıkan projeler"),
    "referanslar": ("07", "Referanslar"),
    "belgeler": ("08", "Belgeler ve iş ortakları"),
}

# ------------------------------------------------------------------------------------------------ kurumsal
HAKKIMIZDA = {
    "baslik": "Hakkımızda",
    "alt_baslik": "Örnek bir alt başlık cümlesi.",
    "giris": ("Örnek Yapı; çatı ve cephe uygulamaları yapan kurgusal bir firmadır. Bu paragraf, katalog şablonunun "
              "giriş metni alanını doldurmak için yazılmış örnek bir metindir."),
    "metin": [
        "Hizmet alanları: sandviç panel, membran çatı, kenet sistemler, kaset cephe ve temel yalıtımı (örnek liste).",
        "Her projede yapı fiziği, iklim ve statik gereklilikler birlikte değerlendirilir (örnek metin).",
    ],
    "ilkeler": [("İlke 1", "Kısa açıklama"), ("İlke 2", "Kısa açıklama"),
                ("İlke 3", "Kısa açıklama"), ("İlke 4", "Kısa açıklama")],
    "yapi_tipleri": ["Sanayi yapıları", "Depo ve lojistik", "Kamu binaları", "Konut"],
    "kaynak": "örnek",
}

VIZYON = "Örnek vizyon cümlesi."
MISYON = "Örnek misyon cümlesi."
VIZYON_UZUN = [VIZYON, "Vizyonun uzun hâli için ikinci örnek paragraf."]
MISYON_UZUN = [MISYON, "Misyonun uzun hâli için ikinci örnek paragraf."]

# ------------------------------------------------------------------------------------------------ mühendislik
MUHENDISLIK = {
    "kod": "M-01",
    "baslik": "Mühendislik hizmetleri",
    "alt_baslik": "Danışmanlık ve uygulama çizimleri (shop drawing)",
    "giris": "Proje planlamasından saha kontrolüne kadar teknik destek (örnek metin).",
    "bloklar": [
        ("Danışmanlık", ["Riskler önceden belirlenir (örnek madde).", "Süreç ve maliyet optimize edilir (örnek madde)."]),
        ("SHOP DRAWING", ["Üretim boyları ve yerleşim planları hazırlanır (örnek madde).",
                          "Metrajlar netleşir, fire azalır (örnek madde)."]),
    ],
    "kaynak": "örnek",
}

SAC_ISLEME = {
    "kod": "M-02",
    "baslik": "Sac işleme merkezi",
    "alt_baslik": "Aksesuar ve tamamlayıcı parçalar",
    "giris": "Panel ve kenet sistemlerin tamamlayıcı aksesuarlarının üretimi (örnek metin).",
    "kunye": [("Malzeme", "Boyalı ve galvaniz sac"), ("Kalınlık", "0,50–3,00 mm"), ("Makas", "3,00 m boy"),
              ("Abkant", "3,00 m boy"), ("Pres", "Eksantrik pres"), ("Alan", "1.000 m² (örnek)")],
    "urunler": ["Sac oluk", "Klips ve semer", "Mahya ve köşe profilleri", "Projeye özel bükümler"],
    "gorseller": [("sistem/sac-1", "Örnek atölye"), ("proje/proje-a-2", "Proje A"),
                  ("sistem/sac-3", "Proje B"), ("sistem/sac-4", "Proje C")],
    "kaynak": "örnek",
}

# ------------------------------------------------------------------------------------------------ sistemler
SISTEMLER = {
    "sandvic": {
        "kod": "S-01", "bolum": "cati",
        "baslik": "Sandviç panel",
        "alt_baslik": "Çatı ve cephe için yalıtımlı panel sistemleri",
        "giris": "İki metal yüzey arasında yalıtım çekirdeği bulunan panel sistemi (örnek metin).",
        "metin": ["Çekirdek PUR, PIR veya taşyünü olabilir (örnek metin)."],
        "kunye": [("Çekirdek", "PUR · PIR · taşyünü"), ("Yüzey", "Galvaniz sac · alüminyum"), ("Boya", "Polyester · PVDF"),
                  ("Yalıtım", "Isı · ses · yangın"), ("Alternatif", "Tek kat trapez sac"), ("Kullanım", "Sanayi, lojistik")],
        "cizim": ("cizimler", "kapak_kesit"), "cizim_baslik": "Sandviç panel çatı ve cephe — tipik kesit",
        "gorseller": [("sistem/sandvic-1", "Proje A · Şehir 1 · 2022"), ("sistem/sandvic-2", "Proje B · Şehir 2 · 2024"),
                      ("sistem/sandvic-3", "Proje C · Şehir 3 · 2021")],
        "projeler": [
            ("Tedarikçi A – Proje A", "Şehir 1", "2022", "12.000", "örnek"),
            ("Tedarikçi B – Proje B", "Şehir 2", "2024", "8.500", "örnek"),
        ],
        "kaynak": "örnek",
    },
    "membran": {
        "kod": "S-02", "bolum": "cati",
        "baslik": "TPO · PVC · EPDM membran",
        "alt_baslik": "Sentetik membranlı çatı su yalıtımı",
        "giris": "Su yalıtımı gerektiren çatılar için sentetik membran sistemi (örnek metin).",
        "metin": ["Mekanik sabitleme veya serbest serme ile uygulanır (örnek metin)."],
        "kunye": [("Malzeme", "TPO · PVC · EPDM"), ("Kalınlık", "1,2–2,0 mm"), ("Birleşim", "Isıyla kaynak"),
                  ("Sabitleme", "Mekanik · yapıştırma"), ("Ömür", "Örnek değer"), ("Avantaj", "Yüksek yansıtıcılık")],
        "cizim": ("cizimler_ek", "membran_cati"), "cizim_baslik": "Mekanik tespitli membran çatı — katmanlar",
        "gorseller": [("sistem/membran-1", "Proje D · Şehir 1 · 2020"), ("sistem/membran-2", "Proje E · Şehir 2 · 2019")],
        "projeler": [("Tedarikçi C – Proje D", "Şehir 1", "2020", "6.000", "örnek")],
        "kaynak": "örnek",
    },
    "kenet": {
        "kod": "S-03", "bolum": "cati",
        "baslik": "Kenet sistemler",
        "alt_baslik": "Vidasız, gizli klipsli metal çatı ve cephe kaplaması",
        "giris": "Kaplama yüzeyi delinmeden konstrüksiyona sabitlenen metal sistem (örnek metin).",
        "metin": ["Hareketli klipsler ısıl genleşmeyi karşılar (örnek metin)."],
        "kunye": [("Uygulama", "Çatı ve cephe"), ("Bağlantı", "Gizli klips"), ("Birleşim", "Kenet makinesi"),
                  ("Yüzey", "Vida izi yok"), ("Genleşme", "Hareketli klips"), ("Kullanım", "Kamu, sanayi, konut")],
        "cizim": ("cizimler", "kenet_detay"), "cizim_baslik": "Kenet çatı detayı",
        "gorseller": [("sistem/kenet-1", "Proje F · Şehir 3 · 2023")],
        "projeler": [("Tedarikçi A – Proje F", "Şehir 3", "2023", "4.000", "örnek")],
        "kaynak": "örnek",
    },
    "kaset": {
        "kod": "S-04", "bolum": "cephe",
        "baslik": "Kaset sistem cephe",
        "alt_baslik": "Havalandırmalı metal kaset cephe kaplaması",
        "giris": "Taşıyıcı alt konstrüksiyon üzerine monte edilen metal kaset cephe (örnek metin).",
        "metin": ["Havalandırmalı yapı su, ısı ve nem kontrolü sağlar (örnek metin)."],
        "kunye": [("Sistem", "Havalandırmalı cephe"), ("Panel", "Metal kaset"), ("Montaj", "Alt konstrüksiyon"),
                  ("Yüzey", "Renk seçenekleri"), ("Kontrol", "Su · ısı · nem"), ("Kullanım", "Ofis, ticari")],
        "cizim": ("cizimler_ek", "kaset_cephe"), "cizim_baslik": "Havalandırmalı kaset cephe — düşey kesit",
        "gorseller": [("sistem/kaset-1", "Proje A · Şehir 1 · 2022")],
        "projeler": [("Tedarikçi B – Proje A", "Şehir 1", "2022", "12.000", "örnek")],
        "kaynak": "örnek",
    },
    "temel": {
        "kod": "S-05", "bolum": "yalitim",
        "baslik": "Temel ve teras yalıtımı",
        "alt_baslik": "Bohçalama yöntemiyle bitümlü membran uygulaması",
        "giris": "Toprakla temas eden yapı bölümlerinin su ve neme karşı korunması (örnek metin).",
        "metin": ["Dik köşe birleşimlerinde pah yapılması önerilir (örnek metin)."],
        "kunye": [("Yöntem", "Bohçalama"), ("Membran", "2 kat bitümlü"), ("Bindirme", "10 / 15 cm"),
                  ("Şaşırtma", "Örnek değer"), ("Kenar", "Membran fazlalığı"), ("Koruma", "Geotekstil keçe")],
        "adimlar": ["Düzgün yüzeyli grobeton hazırlanır.", "İlk kat membran bindirmeli serilir.",
                    "İkinci kat şaşırtılarak yapıştırılır.", "Membran geotekstil keçe ile korunur."],
        "cizim": ("cizimler_ek", "temel_bohcalama"), "cizim_baslik": "Temel yalıtımı — bohçalama kesiti",
        "gorseller": [],
        "projeler": [],
        "kaynak": "örnek",
    },
}

SISTEM_SIRASI = ["sandvic", "membran", "kenet", "kaset", "temel"]

# ------------------------------------------------------------------------------------------------ öne çıkan projeler
PROJELER = {
    "proje-a": {
        "baslik": "Proje A Üretim Tesisi", "isveren": "Tedarikçi A", "yer": "Şehir 1",
        "yil": "2022", "alan": "12.000", "durum": "Tamamlandı", "sektor": "Sanayi",
        "kapsam": ["Çatı paneli", "Cephe paneli", "Işıklık"],
        "metin": "Proje A için çatı ve cephe kaplaması uygulandı (örnek metin).",
        "kaynak": "örnek",
        "gorseller": ["proje/proje-a-1", "proje/proje-a-2", "proje/proje-a-3", "proje/proje-a-4"],
    },
    "proje-b": {
        "baslik": "Proje B Depo Binası", "isveren": "Tedarikçi B", "yer": "Şehir 2",
        "yil": "2024", "alan": "8.500", "durum": "Tamamlandı", "sektor": "Lojistik",
        "kapsam": ["Membran çatı", "Cephe paneli"],
        "metin": "Proje B için membran çatı ve cephe paneli uygulandı (örnek metin).",
        "kaynak": "örnek",
        "gorseller": ["proje/proje-b-1", "proje/proje-b-2", "proje/proje-b-3", "proje/proje-b-4"],
    },
    # ---- yarım sayfalar
    "proje-c": {
        "baslik": "Proje C", "isveren": "Tedarikçi C", "yer": "Şehir 3", "yil": "2021", "alan": "5.000",
        "kapsam": ["Kenet çatı"], "kaynak": "örnek", "gorseller": ["proje/proje-c-1", "proje/proje-c-2"],
    },
    "proje-d": {
        "baslik": "Proje D", "isveren": "Tedarikçi A", "yer": "Şehir 1", "yil": "2020", "alan": "",
        "kapsam": ["Kaset cephe"], "kaynak": "örnek", "gorseller": ["proje/proje-d-1", "proje/proje-d-2"],
    },
}

TAM_SAYFA = ["proje-a", "proje-b"]
YARIM_SAYFA = [("proje-c", "proje-d")]

# ------------------------------------------------------------------------------------------------ eski referanslar
ESKI_REFERANSLAR_KAYNAK = "örnek"
