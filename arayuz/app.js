/* Katalog Seçim Masası — çevrimdışı çalışır (file://). Veri veri.js'ten (window.KATALOG) gelir.
   Durum bu tarayıcının localStorage'ında tutulur; asıl teslim "Dışa Aktar" dosyasıdır. */
(() => {
  "use strict";

  const K = window.KATALOG;
  const $ = (s, el = document) => el.querySelector(s);
  const tr = (n) => Number(n).toLocaleString("tr-TR");

  if (!K || !K.projeler) {
    document.body.innerHTML = '<p style="padding:32px;font:16px system-ui">veri.js bulunamadı. Bu dosyayı klasörün içinden, klasör bütün hâlde açın.</p>';
    return;
  }

  // ------------------------------------------------------------ veri hazırlığı
  const KATEGORI = {
    s: { ad: "Kusur/şikayet klasörü", sinif: "kusur" },
    b: { ad: "Belge/ataşman klasörü", sinif: "belge" },
    l: { ad: "Sevkiyat klasörü", sinif: "belge" },
  };
  const TARIH_KAYNAK = {
    exif: "fotoğrafın kendi bilgisinden",
    dosya_adi: "dosya adından",
    klasor: "klasör adından (yaklaşık)",
  };
  const projeByKod = new Map(K.projeler.map((p) => [p.kod, p]));
  const resimByProje = new Map();
  const resimById = new Map(); // "kod|id" → resim
  const uyeler = new Map(); // "kod|id" → [benzer üyeler]
  for (const p of K.projeler) {
    const liste = K.resimler[p.kod] || [];
    resimByProje.set(p.kod, liste);
    for (const r of liste) resimById.set(p.kod + "|" + r.i, r);
    for (const r of liste) {
      if (r.b) {
        const a = p.kod + "|" + r.b;
        if (!uyeler.has(a)) uyeler.set(a, []);
        uyeler.get(a).push(r);
      }
    }
  }

  const trNorm = (s) =>
    (s || "")
      .replace(/[İIı]/g, "I").replace(/i/g, "I")
      .replace(/[Şş]/g, "S").replace(/[Ğğ]/g, "G").replace(/[Üü]/g, "U")
      .replace(/[Öö]/g, "O").replace(/[Çç]/g, "C")
      .normalize("NFKD").replace(/[̀-ͯ]/g, "")
      .toUpperCase();

  // ------------------------------------------------------------ kalıcı durum
  const ANAHTAR = "katalog-secim:" + K.paket;
  const TERCIH = "katalog-secim:tercih";
  let depoCalisiyor = true;

  function depoOku(anahtar) {
    try { return JSON.parse(localStorage.getItem(anahtar) || "null"); }
    catch (e) { depoCalisiyor = false; return null; }
  }
  function depoYaz(anahtar, deger) {
    try { localStorage.setItem(anahtar, JSON.stringify(deger)); return true; }
    catch (e) { depoCalisiyor = false; return false; }
  }

  // Paket yeniden kurulunca (ör. bulanıklar ayıklandı) bu tarayıcıdaki son paketin seçimleri taşınır;
  // bu pakette olmayan fotoğraflar düşer.
  let tasimaBildirimi = null;
  function oncekiPaketiTasi() {
    let en = null;
    try {
      for (let i = 0; i < localStorage.length; i++) {
        const a = localStorage.key(i);
        if (!a || !a.startsWith("katalog-secim:") || a === ANAHTAR || a === TERCIH) continue;
        const v = depoOku(a);
        if (v && v.projeler && (!en || (v.sonKayit || "") > (en.v.sonKayit || ""))) en = { a, v };
      }
    } catch (e) { return null; }
    if (!en) return null;
    let tasinan = 0, dusen = 0;
    for (const [kod, p] of Object.entries(en.v.projeler)) {
      const s = (p.s || []).filter((id) => resimById.has(kod + "|" + id));
      tasinan += s.length;
      dusen += (p.s || []).length - s.length;
      p.s = s;
      if (p.kapak && !s.includes(p.kapak)) p.kapak = null;
    }
    tasimaBildirimi = `Önceki paketteki seçimleriniz taşındı: ${tasinan} fotoğraf` +
      (dusen ? `, ${dusen} fotoğraf bu pakette artık yok (ayıklandı).` : ".");
    depoYaz(ANAHTAR, en.v);
    return en.v;
  }

  const kayitli = depoOku(ANAHTAR) || oncekiPaketiTasi() || {};
  const durum = {
    secen: kayitli.secen || "",
    projeler: {},
    degisiklik: kayitli.degisiklik || 0,
    sonDisa: kayitli.sonDisa || null,
    sonKayit: kayitli.sonKayit || null,
    acikProje: kayitli.acikProje || null,
  };
  for (const [kod, pd] of Object.entries(kayitli.projeler || {})) {
    if (!projeByKod.has(kod)) continue;
    durum.projeler[kod] = { d: pd.d || null, kapak: pd.kapak || null, s: new Set(pd.s || []), not: pd.not || "" };
  }
  const tercih = Object.assign({ gruplama: "klasor", satir: 190 }, depoOku(TERCIH) || {});

  function pd(kod) {
    if (!durum.projeler[kod]) durum.projeler[kod] = { d: null, kapak: null, s: new Set(), not: "" };
    return durum.projeler[kod];
  }

  let kayitZamanlayici = null;
  function kaydet(degisti = true) {
    if (degisti) durum.degisiklik++;
    clearTimeout(kayitZamanlayici);
    kayitZamanlayici = setTimeout(() => {
      const veri = {
        secen: durum.secen, degisiklik: durum.degisiklik, sonDisa: durum.sonDisa,
        sonKayit: new Date().toISOString(), acikProje: acikKod, projeler: {},
      };
      for (const [kod, p] of Object.entries(durum.projeler)) {
        if (p.d || p.kapak || p.s.size || p.not) veri.projeler[kod] = { d: p.d, kapak: p.kapak, s: [...p.s], not: p.not };
      }
      if (depoYaz(ANAHTAR, veri)) durum.sonKayit = veri.sonKayit;
      kayitDurumuGoster();
    }, 250);
    if (degisti && durum.degisiklik > 0 && durum.degisiklik % 50 === 0) {
      bildir(`${durum.degisiklik} değişiklik dışa aktarılmadı. Dışa Aktar'a basıp dosyayı saklayın.`, true);
    }
  }
  function kayitDurumuGoster() {
    const el = $("#kayitDurumu");
    el.classList.remove("uyari");
    if (!depoCalisiyor) {
      el.textContent = "Otomatik kayıt kapalı — sık sık Dışa Aktar";
      el.classList.add("uyari");
      return;
    }
    if (!durum.sonKayit) { el.textContent = "Henüz değişiklik yok"; return; }
    const saat = new Date(durum.sonKayit).toLocaleTimeString("tr-TR", { hour: "2-digit", minute: "2-digit" });
    if (durum.degisiklik >= 50) {
      el.textContent = `${tr(durum.degisiklik)} değişiklik dışa aktarılmadı`;
      el.classList.add("uyari");
    } else {
      el.textContent = `Bu tarayıcıda kaydedildi ${saat}`;
    }
  }

  // ------------------------------------------------------------ bildirim
  let bildirimZ = null;
  function bildir(metin, uyari = false) {
    const el = $("#bildirim");
    el.textContent = metin;
    el.classList.toggle("uyari", uyari);
    el.hidden = false;
    clearTimeout(bildirimZ);
    bildirimZ = setTimeout(() => (el.hidden = true), uyari ? 6000 : 2600);
  }

  // ------------------------------------------------------------ yardımcılar
  const AYLAR = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"];
  const gunEtiket = (t) => { const [y, a, g] = t.slice(0, 10).split("-"); return `${+g} ${AYLAR[+a - 1]} ${y}`; };
  const ayEtiket = (t) => { const [y, a] = t.slice(0, 7).split("-"); return `${AYLAR[+a - 1]} ${y}`; };
  const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const siraAnahtar = (r) => (r.t || "9999") + "|" + r.k + "|" + r.a;

  function projeSayilari(kod) {
    const p = durum.projeler[kod];
    return { secili: p ? p.s.size : 0, kapak: p ? p.kapak : null, d: p ? p.d : null };
  }

  // ------------------------------------------------------------ üst çubuk
  function ustGuncelle() {
    let incelenen = 0, secili = 0;
    for (const p of K.projeler) {
      const s = projeSayilari(p.kod);
      if (s.d) incelenen++;
      secili += s.secili;
    }
    $("#incelenenSayi").textContent = tr(incelenen);
    $("#projeSayi").textContent = tr(K.projeler.length);
    $("#ilerlemeDolu").style.width = (100 * incelenen / K.projeler.length).toFixed(1) + "%";
    $("#toplamSecili").textContent = tr(secili);
  }

  // ------------------------------------------------------------ proje defteri
  let projeSuzgec = "hepsi";
  let acikKod = null;

  function projeSatiri(p) {
    const s = projeSayilari(p.kod);
    const durumAd = s.d === "incelendi" ? "incelendi" : s.d === "yok" ? "yok" : "bekliyor";
    let etiket = "";
    if (s.d === "incelendi" && !s.kapak) etiket = '<span class="etiket-mini kapaksiz">kapak yok</span>';
    else if (s.kapak) etiket = '<span class="etiket-mini kapakli">kapak</span>';
    return `<button type="button" class="proje" data-kod="${esc(p.kod)}" data-durum="${durumAd}"${p.kod === acikKod ? ' aria-current="true"' : ""}>
      <span class="proje-nokta" aria-hidden="true"></span>
      <span class="proje-kod">${esc(p.kod)}</span>
      <span class="proje-say">${s.secili ? `<span class="secili">${tr(s.secili)} seçili</span>` : `<span>${tr(p.n)}</span>`}${etiket}</span>
      <span class="proje-ad">${esc(p.ad)}</span>
    </button>`;
  }

  function projeListesiCiz() {
    const q = trNorm($("#aramaKutusu").value.trim());
    const gruplar = new Map();
    for (const p of K.projeler) {
      const s = projeSayilari(p.kod);
      if (projeSuzgec === "bekleyen" && s.d) continue;
      if (projeSuzgec === "biten" && !s.d) continue;
      if (q && !trNorm(p.kod + " " + p.ad).includes(q)) continue;
      if (!gruplar.has(p.yil)) gruplar.set(p.yil, []);
      gruplar.get(p.yil).push(p);
    }
    let html = "";
    for (const [yil, liste] of gruplar) {
      html += `<div class="yil"><span>${yil || "Kodsuz"}</span><small>${liste.length} proje</small></div>`;
      html += liste.map(projeSatiri).join("");
    }
    $("#projeListesi").innerHTML = html || '<p class="bos-liste">Aramaya uyan proje yok.</p>';
  }

  function projeSatiriGuncelle(kod) {
    const eski = $(`.proje[data-kod="${CSS.escape(kod)}"]`);
    if (!eski) return;
    const tmp = document.createElement("div");
    tmp.innerHTML = projeSatiri(projeByKod.get(kod));
    eski.replaceWith(tmp.firstElementChild);
  }

  // ------------------------------------------------------------ proje başı
  function projeBasCiz() {
    const p = projeByKod.get(acikKod);
    const d = pd(acikKod);
    const liste = resimByProje.get(acikKod);
    const kume = liste.filter((r) => r.n).length;
    const yan = liste.filter((r) => r.c !== "f").length;
    const tarihsiz = liste.filter((r) => !r.t).length;
    const tarihli = liste.filter((r) => r.t).map((r) => r.t).sort();
    const aralik = tarihli.length ? (ayEtiket(tarihli[0]) === ayEtiket(tarihli[tarihli.length - 1]) ? ayEtiket(tarihli[0]) : `${ayEtiket(tarihli[0])} – ${ayEtiket(tarihli[tarihli.length - 1])}`) : "tarih yok";
    const kapak = d.kapak ? resimById.get(acikKod + "|" + d.kapak) : null;
    const idx = K.projeler.findIndex((x) => x.kod === acikKod);
    $("#projeBas").innerHTML = `
      <div>
        <div class="pb-kod" title="Klasör: ${esc(p.klasor)}">${esc(p.kod)}</div>
        <h1 class="pb-ad">${esc(p.ad)}</h1>
        <div class="pb-sayilar">
          <span><b>${tr(liste.length)}</b> resim</span>
          <span><b id="pbSecili">${tr(d.s.size)}</b> seçili</span>
          <span>${esc(aralik)}</span>
          ${kume ? `<span>${tr(kume)} benzer kümesi</span>` : ""}
          ${yan ? `<span>${tr(yan)} yan klasör resmi</span>` : ""}
          ${tarihsiz ? `<span>${tr(tarihsiz)} tarihsiz</span>` : ""}
        </div>
        <div class="pb-eylem">
          <button type="button" class="durum-dugme incelendi" data-durum="incelendi" aria-pressed="${d.d === "incelendi"}">İncelendi</button>
          <button type="button" class="durum-dugme yok" data-durum="yok" aria-pressed="${d.d === "yok"}">Katalogda yok</button>
          <span class="gecis">
            <button type="button" class="dugme" data-git="-1" ${idx <= 0 ? "disabled" : ""}>← Önceki proje</button>
            <button type="button" class="dugme" data-git="1" ${idx >= K.projeler.length - 1 ? "disabled" : ""}>Sonraki proje →</button>
          </span>
        </div>
      </div>
      <div class="kapak-yuva">
        <span class="kapak-yuva-etiket">Kapak</span>
        ${kapak
          ? `<div class="kapak-cerceve dolu" data-ac="${esc(kapak.i)}" title="Kapağı büyüt"><img src="img/k/${kapak.i}.webp" alt="Kapak: ${esc(kapak.a)}"></div>`
          : `<div class="kapak-cerceve">Henüz kapak yok<br>fotoğraftaki ★ ya da K</div>`}
      </div>
      ${d.d === "yok" ? '<div class="yok-uyari">Bu proje katalogda yer almayacak olarak işaretlendi. Seçimler saklanır ama kataloğa alınmaz.</div>' : ""}
      <div class="not-alani">
        <label class="gorunmez" for="projeNotu">Proje notu</label>
        <textarea id="projeNotu" rows="1" placeholder="Not (isteğe bağlı) — ör. drone çekimleri daha iyi, bina adı…">${esc(d.not)}</textarea>
      </div>`;
  }

  // ------------------------------------------------------------ ızgara
  let gruplama = tercih.gruplama;
  let gorunum = "hepsi";
  const acikKumeler = new Set();
  let kapaliBolumler = new Map(); // bölüm anahtarı → true/false (kullanıcı değiştirdiyse)
  let sira = []; // büyük görünümde gezinme sırası (DOM'daki görünür kareler)

  function kareHtml(r, uyeMi = false) {
    const d = pd(acikKod);
    const secili = d.s.has(r.i), kapak = d.kapak === r.i;
    const o = (r.w / r.h).toFixed(4);
    const rozet = [];
    if (KATEGORI[r.c]) rozet.push(`<span class="rozet ${KATEGORI[r.c].sinif}">${KATEGORI[r.c].ad}</span>`);
    if (r.q) rozet.push('<span class="rozet kucuk">Düşük çözünürlük</span>');
    if (r.d) rozet.push(`<span class="rozet" title="Aynı dosya bu projelerde de var">Ayrıca: ${esc(r.d.join(", "))}</span>`);
    const anahtar = acikKod + "|" + r.i;
    const kumeAcik = acikKumeler.has(anahtar);
    const benzer = !uyeMi && r.n && gorunum === "hepsi"
      ? `<button type="button" class="benzer-dugme" data-kume="${r.i}" aria-expanded="${kumeAcik}" title="${kumeAcik ? "Benzerleri gizle" : "Neredeyse aynı " + r.n + " fotoğraf daha"}">${kumeAcik ? "−" : "+"}${r.n} benzer</button>`
      : "";
    return `<div class="kare${secili ? " secili" : ""}${kapak ? " kapak" : ""}${uyeMi ? " uye" : ""}" tabindex="0" data-i="${r.i}" style="--o:${o}" aria-label="${esc(r.a)}${secili ? ", seçili" : ""}${kapak ? ", kapak" : ""}">
      <img src="img/k/${r.i}.webp" alt="" loading="lazy" decoding="async" draggable="false">
      <button type="button" class="sec-daire" aria-label="${secili ? "Seçimi kaldır" : "Seç"}" aria-pressed="${secili}"><svg viewBox="0 0 16 16"><path d="M3 8.5l3.2 3.2L13 5"/></svg></button>
      <button type="button" class="kapak-dugme" aria-label="${kapak ? "Kapağı kaldır" : "Kapak yap"}" title="${kapak ? "Kapağı kaldır" : "Kapak yap (K)"}">★</button>
      <div class="rozetler">${rozet.join("")}${benzer}</div>
    </div>`;
  }

  function bolumleriKur(liste) {
    // liste: gösterilecek temsilciler (hepsi modunda) ya da düz liste
    const bolumler = new Map();
    for (const r of liste) {
      let anahtar, ad, alt;
      if (gruplama === "klasor") {
        const parca = r.k ? r.k.split("\\") : [];
        anahtar = "k:" + (parca[0] || "");
        ad = parca[0] || "(proje klasörü)";
        alt = parca.slice(1).join(" › ");
      } else {
        anahtar = "t:" + (r.t ? r.t.slice(0, 7) : "yok");
        ad = r.t ? ayEtiket(r.t) : "Tarihsiz";
        alt = r.t ? gunEtiket(r.t) : "";
      }
      if (!bolumler.has(anahtar)) bolumler.set(anahtar, { anahtar, ad, resimler: [], ilkTarih: null });
      const b = bolumler.get(anahtar);
      b.resimler.push({ r, alt });
      if (r.t && (!b.ilkTarih || r.t < b.ilkTarih)) b.ilkTarih = r.t;
    }
    const dizi = [...bolumler.values()];
    dizi.sort((a, b) => {
      if (gruplama === "tarih") return (a.anahtar === "t:yok") - (b.anahtar === "t:yok") || a.anahtar.localeCompare(b.anahtar);
      return (a.ilkTarih ? 0 : 1) - (b.ilkTarih ? 0 : 1) || (a.ilkTarih || "").localeCompare(b.ilkTarih || "") || a.ad.localeCompare(b.ad, "tr");
    });
    for (const b of dizi) {
      if (gruplama === "klasor") {
        // alt klasörleri ilk tarihlerine göre sırala, içeride tarih sırası
        const altIlk = new Map();
        for (const { r, alt } of b.resimler) {
          const t = r.t || "9999";
          if (!altIlk.has(alt) || t < altIlk.get(alt)) altIlk.set(alt, t);
        }
        b.resimler.sort((x, y) => altIlk.get(x.alt).localeCompare(altIlk.get(y.alt)) || x.alt.localeCompare(y.alt, "tr") || siraAnahtar(x.r).localeCompare(siraAnahtar(y.r)));
      } else {
        b.resimler.sort((x, y) => siraAnahtar(x.r).localeCompare(siraAnahtar(y.r)));
      }
      b.yanMi = b.resimler.every(({ r }) => r.c !== "f");
    }
    return dizi;
  }

  function izgaraCiz() {
    const d = pd(acikKod);
    const tum = resimByProje.get(acikKod);
    let liste;
    if (gorunum === "hepsi") liste = tum.filter((r) => !r.b);
    else if (gorunum === "secili") liste = tum.filter((r) => d.s.has(r.i));
    else liste = tum.filter((r) => !d.s.has(r.i));

    sira = [];
    if (!liste.length) {
      $("#izgara").innerHTML = `<p class="bos-izgara">${gorunum === "secili" ? "Bu projede henüz seçili fotoğraf yok." : "Gösterilecek fotoğraf yok."}</p>`;
      return;
    }
    const parcalar = [];
    for (const b of bolumleriKur(liste)) {
      const kullanici = kapaliBolumler.get(acikKod + "|" + b.anahtar);
      const kapali = kullanici !== undefined ? kullanici : (gruplama === "klasor" && gorunum === "hepsi" && b.yanMi && b.resimler.length > 0);
      const secSay = b.resimler.filter(({ r }) => d.s.has(r.i)).length;
      const kat = b.yanMi && b.resimler[0] && KATEGORI[b.resimler[0].r.c];
      parcalar.push(`<section class="bolum">
        <button type="button" class="bolum-bas" data-bolum="${esc(b.anahtar)}" aria-expanded="${!kapali}">
          <span class="bolum-ok" aria-hidden="true">${kapali ? "▸" : "▾"}</span>
          <span class="bolum-ad">${esc(b.ad)}</span>
          <span class="bolum-say">${tr(b.resimler.length)} resim${secSay ? ` · <span class="secili">${tr(secSay)} seçili</span>` : ""}</span>
          ${kat ? `<span class="rozet ${kat.sinif}" style="position:static">${kat.ad}</span>` : ""}
          ${kapali ? '<span class="bolum-kapali-not">— açmak için tıklayın</span>' : ""}
        </button>`);
      if (!kapali) {
        parcalar.push('<div class="satirlar">');
        let sonAlt = null;
        for (const { r, alt } of b.resimler) {
          if (alt !== sonAlt) {
            if (alt) parcalar.push(`<div class="gun">${esc(alt)}</div>`);
            sonAlt = alt;
          }
          parcalar.push(kareHtml(r));
          sira.push(r);
          if (gorunum === "hepsi" && r.n && acikKumeler.has(acikKod + "|" + r.i)) {
            for (const u of uyeler.get(acikKod + "|" + r.i) || []) {
              parcalar.push(kareHtml(u, true));
              sira.push(u);
            }
          }
        }
        parcalar.push("</div>");
      }
      parcalar.push("</section>");
    }
    $("#izgara").innerHTML = parcalar.join("");
  }

  function kareGuncelle(id) {
    const d = pd(acikKod);
    for (const el of document.querySelectorAll(`.kare[data-i="${id}"]`)) {
      const secili = d.s.has(id), kapak = d.kapak === id;
      el.classList.toggle("secili", secili);
      el.classList.toggle("kapak", kapak);
      const sd = el.querySelector(".sec-daire");
      sd.setAttribute("aria-pressed", secili);
      sd.setAttribute("aria-label", secili ? "Seçimi kaldır" : "Seç");
      el.querySelector(".kapak-dugme").setAttribute("aria-label", kapak ? "Kapağı kaldır" : "Kapak yap");
    }
  }

  function sayilariGuncelle(kapakDegisti = false) {
    const d = pd(acikKod);
    const pb = $("#pbSecili");
    if (pb) pb.textContent = tr(d.s.size);
    for (const bas of document.querySelectorAll(".bolum-bas")) {
      const bolum = bas.closest(".bolum");
      const ids = [...bolum.querySelectorAll(".kare")].map((e) => e.dataset.i);
      const say = bas.querySelector(".bolum-say");
      if (!ids.length) continue;
      const n = ids.filter((i) => d.s.has(i)).length;
      const toplam = say.textContent.split(" resim")[0];
      say.innerHTML = `${toplam} resim${n ? ` · <span class="secili">${tr(n)} seçili</span>` : ""}`;
    }
    if (kapakDegisti) projeBasCiz();
    projeSatiriGuncelle(acikKod);
    ustGuncelle();
  }

  // ------------------------------------------------------------ seçim işlemleri
  function secDegistir(id, zorla) {
    const d = pd(acikKod);
    const simdi = d.s.has(id);
    const yeni = zorla === undefined ? !simdi : zorla;
    if (yeni === simdi) return;
    let kapakDegisti = false;
    if (yeni) d.s.add(id);
    else {
      d.s.delete(id);
      if (d.kapak === id) { d.kapak = null; kapakDegisti = true; bildir("Kapak kaldırıldı — seçilmeyen fotoğraf kapak olamaz."); }
    }
    kareGuncelle(id);
    sayilariGuncelle(kapakDegisti);
    kaydet();
    if (buyukAcik()) buyukBilgiCiz();
  }

  function kapakDegistir(id) {
    const d = pd(acikKod);
    const eski = d.kapak;
    if (eski === id) {
      d.kapak = null;
      bildir("Kapak kaldırıldı.");
    } else {
      d.kapak = id;
      if (!d.s.has(id)) d.s.add(id);
      bildir(eski ? "Kapak değiştirildi." : "Kapak seçildi.");
    }
    if (eski) kareGuncelle(eski);
    kareGuncelle(id);
    sayilariGuncelle(true);
    kaydet();
    if (buyukAcik()) buyukBilgiCiz();
  }

  function durumDegistir(yeni) {
    const d = pd(acikKod);
    d.d = d.d === yeni ? null : yeni;
    projeBasCiz();
    projeSatiriGuncelle(acikKod);
    ustGuncelle();
    kaydet();
    if (d.d === "incelendi") {
      bildir(d.kapak ? "Proje incelendi olarak işaretlendi." : "İncelendi işaretlendi — bu projenin kapağı henüz yok.", !d.kapak);
    }
  }

  // ------------------------------------------------------------ proje açma
  function projeAc(kod, kaydir = true) {
    if (!projeByKod.has(kod)) return;
    acikKod = kod;
    acikKumeler.clear();
    for (const el of document.querySelectorAll(".proje[aria-current]")) el.removeAttribute("aria-current");
    const satir = $(`.proje[data-kod="${CSS.escape(kod)}"]`);
    if (satir) {
      satir.setAttribute("aria-current", "true");
      if (kaydir) satir.scrollIntoView({ block: "nearest" });
    }
    projeBasCiz();
    izgaraCiz();
    $("#masa").scrollTop = 0;
    kaydet(false);
  }

  function projeGit(yon) {
    const idx = K.projeler.findIndex((x) => x.kod === acikKod);
    const yeni = K.projeler[idx + yon];
    if (yeni) projeAc(yeni.kod);
  }

  // ------------------------------------------------------------ büyük görünüm
  let buyukIdx = -1;
  const buyukAcik = () => !$("#buyuk").hidden;

  function buyukAc(id) {
    const i = sira.findIndex((r) => r.i === id);
    if (i < 0) return;
    buyukIdx = i;
    $("#buyuk").hidden = false;
    document.body.style.overflow = "hidden";
    buyukCiz();
    $("#buyukKapat").focus({ preventScroll: true });
  }
  function buyukKapat() {
    $("#buyuk").hidden = true;
    document.body.style.overflow = "";
    const r = sira[buyukIdx];
    if (r) {
      const el = $(`.kare[data-i="${r.i}"]`);
      if (el) { el.scrollIntoView({ block: "nearest" }); el.focus({ preventScroll: true }); }
    }
  }
  function buyukCiz() {
    const r = sira[buyukIdx];
    if (!r) return;
    const img = $("#buyukImg");
    img.src = `img/b/${r.i}.webp`;
    img.alt = r.a;
    for (const j of [buyukIdx - 1, buyukIdx + 1]) {
      if (sira[j]) new Image().src = `img/b/${sira[j].i}.webp`;
    }
    $("#buyukSayac").textContent = `${tr(buyukIdx + 1)} / ${tr(sira.length)}`;
    const p = projeByKod.get(acikKod);
    $("#buyukProje").textContent = `${p.kod} · ${p.ad}`;
    $("#buyukOnceki").disabled = buyukIdx <= 0;
    $("#buyukSonraki").disabled = buyukIdx >= sira.length - 1;
    buyukBilgiCiz();
  }
  function buyukBilgiCiz() {
    const r = sira[buyukIdx];
    const d = pd(acikKod);
    const secili = d.s.has(r.i), kapak = d.kapak === r.i;
    $(".buyuk-resim").classList.toggle("secili", secili);
    $(".buyuk-resim").classList.toggle("kapak", kapak);
    const tarih = r.t
      ? `${gunEtiket(r.t)}${r.ts !== "klasor" && !r.t.endsWith("T00:00:00") ? " " + r.t.slice(11, 16) : ""} <span class="yaklasik">· ${TARIH_KAYNAK[r.ts] || ""}</span>`
      : '<span class="yaklasik">Bilinmiyor</span>';
    const satirlar = [
      ["Dosya", esc(r.a), "kod"],
      ["Klasör", esc(r.k || "(proje klasörü)"), ""],
      ["Tarih", tarih, ""],
      ["Ölçü", `${tr(r.w)} × ${tr(r.h)} px`, "kod"],
    ];
    if (KATEGORI[r.c]) satirlar.push(["Not", KATEGORI[r.c].ad, ""]);
    if (r.d) satirlar.push(["Ayrıca", esc(r.d.join(", ")), "kod"]);
    if (r.b) satirlar.push(["Benzer", "Neredeyse aynı bir fotoğrafın kopyası/seri çekimi", ""]);
    else if (r.n) satirlar.push(["Benzer", `${r.n} neredeyse aynı fotoğraf daha var`, ""]);
    $("#buyukBilgi").innerHTML = satirlar.map(([dt, dd, s]) => `<div><dt>${dt}</dt><dd class="${s}">${dd}</dd></div>`).join("");
    const sb = $("#buyukSec");
    sb.className = "dugme-koyu" + (secili ? " aktif-secim" : "");
    sb.innerHTML = `${secili ? "✓ Seçildi" : "Seç"} <kbd>Boşluk</kbd>`;
    const kb = $("#buyukKapak");
    kb.className = "dugme-koyu" + (kapak ? " aktif-kapak" : "");
    kb.innerHTML = `${kapak ? "★ Kapak" : "☆ Kapak yap"} <kbd>K</kbd>`;
  }
  function buyukGit(yon) {
    const j = buyukIdx + yon;
    if (j < 0 || j >= sira.length) return;
    buyukIdx = j;
    buyukCiz();
  }

  // ------------------------------------------------------------ dışa / içe aktarma
  function disaAktar() {
    const projeler = {};
    let incelenen = 0, yok = 0, secili = 0, kapakli = 0;
    for (const p of K.projeler) {
      const d = durum.projeler[p.kod] || { d: null, kapak: null, s: new Set(), not: "" };
      const liste = resimByProje.get(p.kod);
      const yolu = (id) => { const r = resimById.get(p.kod + "|" + id); return r ? (r.k ? r.k + "\\" : "") + r.a : null; };
      const secilen = liste.filter((r) => d.s.has(r.i)).sort((a, b) => siraAnahtar(a).localeCompare(siraAnahtar(b))).map((r) => r.i);
      if (d.d === "incelendi") incelenen++;
      if (d.d === "yok") yok++;
      secili += secilen.length;
      if (d.kapak) kapakli++;
      projeler[p.kod] = {
        ad: p.ad,
        klasor: p.klasor,
        durum: d.d === "incelendi" ? "incelendi" : d.d === "yok" ? "katalogda_yok" : "bekliyor",
        kapak: d.kapak,
        kapak_dosya: d.kapak ? yolu(d.kapak) : null,
        secilen,
        secilen_dosyalar: secilen.map(yolu),
        not: d.not,
      };
    }
    const veri = {
      arac: "Katalog Seçim Masası",
      surum: 1,
      paket: K.paket,
      secen: durum.secen,
      tarih: new Date().toISOString(),
      ozet: { proje: K.projeler.length, incelenen, katalogda_yok: yok, secili_resim: secili, kapakli_proje: kapakli },
      projeler,
    };
    const ad = (durum.secen || "secim").normalize("NFKD").replace(/[̀-ͯ]/g, "").replace(/ı/g, "i").replace(/İ/g, "I").replace(/[^\w]+/g, "-").replace(/^-|-$/g, "") || "secim";
    const z = new Date();
    const damga = `${z.getFullYear()}-${String(z.getMonth() + 1).padStart(2, "0")}-${String(z.getDate()).padStart(2, "0")}_${String(z.getHours()).padStart(2, "0")}${String(z.getMinutes()).padStart(2, "0")}`;
    const blob = new Blob([JSON.stringify(veri, null, 1)], { type: "application/json" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = `secimler_${ad}_${damga}.json`;
    document.body.appendChild(a);
    a.click();
    setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 1000);
    durum.degisiklik = 0;
    durum.sonDisa = z.toISOString();
    kaydet(false);
    bildir(`${a.download} indirildi (İndirilenler klasörü). ${tr(secili)} resim, ${tr(incelenen)} incelenen proje.`);
  }

  function iceAktar(dosya) {
    const fr = new FileReader();
    fr.onload = () => {
      let v;
      try { v = JSON.parse(fr.result); } catch (e) { bildir("Dosya okunamadı: geçerli bir seçim dosyası değil.", true); return; }
      if (!v || !v.projeler || v.arac !== "Katalog Seçim Masası") { bildir("Bu dosya bir Katalog Seçim Masası dosyası değil.", true); return; }
      let uyari = "Mevcut seçimlerin yerine bu dosyadakiler yüklensin mi?";
      if (v.paket !== K.paket) uyari = `Dosya başka bir paket sürümünden (${v.paket}). Eşleşen fotoğraflar yüklenecek.\n\n` + uyari;
      if (!confirm(uyari)) return;
      let bilinmeyen = 0, yuklenen = 0;
      durum.projeler = {};
      for (const [kod, pv] of Object.entries(v.projeler)) {
        if (!projeByKod.has(kod)) { bilinmeyen += (pv.secilen || []).length; continue; }
        const s = new Set();
        for (const id of pv.secilen || []) {
          if (resimById.has(kod + "|" + id)) { s.add(id); yuklenen++; } else bilinmeyen++;
        }
        const kapak = pv.kapak && s.has(pv.kapak) ? pv.kapak : null;
        durum.projeler[kod] = { d: pv.durum === "incelendi" ? "incelendi" : pv.durum === "katalogda_yok" ? "yok" : null, kapak, s, not: pv.not || "" };
      }
      if (v.secen && !durum.secen) durum.secen = v.secen;
      durum.degisiklik = 0;
      kaydet(false);
      projeListesiCiz();
      ustGuncelle();
      projeAc(acikKod || K.projeler[0].kod);
      bildir(`${tr(yuklenen)} seçim yüklendi${bilinmeyen ? `, ${tr(bilinmeyen)} fotoğraf bu pakette bulunamadı` : ""}.`, bilinmeyen > 0);
    };
    fr.readAsText(dosya, "utf-8");
  }

  // ------------------------------------------------------------ karşılama
  function karsilamaAc() {
    $("#secenAdi").value = durum.secen;
    $("#karsilama").hidden = false;
    $("#secenAdi").focus();
  }
  function karsilamaKapat() {
    const ad = $("#secenAdi").value.trim();
    if (ad !== durum.secen) { durum.secen = ad; kaydet(false); }
    $("#karsilama").hidden = true;
  }

  // ------------------------------------------------------------ olaylar
  function bolumluBagla(el, secili, degisince) {
    for (const b of el.querySelectorAll("button")) b.setAttribute("aria-pressed", b.dataset.deger === secili);
    el.addEventListener("click", (e) => {
      const b = e.target.closest("button");
      if (!b) return;
      for (const x of el.querySelectorAll("button")) x.setAttribute("aria-pressed", x === b);
      degisince(b.dataset.deger);
    });
  }

  $("#projeListesi").addEventListener("click", (e) => {
    const b = e.target.closest(".proje");
    if (b) projeAc(b.dataset.kod, false);
  });
  $("#aramaKutusu").addEventListener("input", projeListesiCiz);
  bolumluBagla($("#projeSuzgec"), "hepsi", (v) => { projeSuzgec = v; projeListesiCiz(); });
  bolumluBagla($("#gruplama"), gruplama, (v) => { gruplama = v; tercih.gruplama = v; depoYaz(TERCIH, tercih); kapaliBolumler = new Map(); izgaraCiz(); });
  bolumluBagla($("#gorunum"), "hepsi", (v) => { gorunum = v; izgaraCiz(); });

  const boyut = $("#boyutAyar");
  boyut.value = tercih.satir;
  document.documentElement.style.setProperty("--satir", tercih.satir + "px");
  boyut.addEventListener("input", () => {
    document.documentElement.style.setProperty("--satir", boyut.value + "px");
    tercih.satir = +boyut.value;
    depoYaz(TERCIH, tercih);
  });

  $("#projeBas").addEventListener("click", (e) => {
    const dd = e.target.closest(".durum-dugme");
    if (dd) return durumDegistir(dd.dataset.durum);
    const git = e.target.closest("[data-git]");
    if (git) return projeGit(+git.dataset.git);
    const kap = e.target.closest("[data-ac]");
    if (kap) {
      if (!sira.some((r) => r.i === kap.dataset.ac)) {
        // kapak kapalı bir bölümde ya da süzgeç dışında olabilir: tek resimle aç
        sira = [resimById.get(acikKod + "|" + kap.dataset.ac)];
      }
      buyukAc(kap.dataset.ac);
    }
  });
  $("#projeBas").addEventListener("input", (e) => {
    if (e.target.id === "projeNotu") { pd(acikKod).not = e.target.value; kaydet(); }
  });

  $("#izgara").addEventListener("click", (e) => {
    const bas = e.target.closest(".bolum-bas");
    if (bas) {
      const a = acikKod + "|" + bas.dataset.bolum;
      kapaliBolumler.set(a, bas.getAttribute("aria-expanded") === "true");
      izgaraCiz();
      return;
    }
    const kare = e.target.closest(".kare");
    if (!kare) return;
    const id = kare.dataset.i;
    if (e.target.closest(".sec-daire")) return secDegistir(id);
    if (e.target.closest(".kapak-dugme")) return kapakDegistir(id);
    const kb = e.target.closest(".benzer-dugme");
    if (kb) {
      const a = acikKod + "|" + kb.dataset.kume;
      acikKumeler.has(a) ? acikKumeler.delete(a) : acikKumeler.add(a);
      const y = $("#masa").scrollTop;
      izgaraCiz();
      $("#masa").scrollTop = y;
      return;
    }
    buyukAc(id);
  });
  $("#izgara").addEventListener("keydown", (e) => {
    const kare = e.target.closest(".kare");
    if (!kare || e.target !== kare) return;
    if (e.key === " ") { e.preventDefault(); secDegistir(kare.dataset.i); }
    else if (e.key === "Enter") { e.preventDefault(); buyukAc(kare.dataset.i); }
    else if (e.key === "k" || e.key === "K") { e.preventDefault(); kapakDegistir(kare.dataset.i); }
  });

  $("#buyukKapat").addEventListener("click", buyukKapat);
  $("#buyukOnceki").addEventListener("click", () => buyukGit(-1));
  $("#buyukSonraki").addEventListener("click", () => buyukGit(1));
  $("#buyukSec").addEventListener("click", () => secDegistir(sira[buyukIdx].i));
  $("#buyukKapak").addEventListener("click", () => kapakDegistir(sira[buyukIdx].i));
  $("#buyukImg").addEventListener("dblclick", () => secDegistir(sira[buyukIdx].i));

  document.addEventListener("keydown", (e) => {
    const yazma = e.target.matches("input, textarea");
    if (!$("#karsilama").hidden) {
      if (e.key === "Escape" || (e.key === "Enter" && !e.target.matches("textarea"))) { e.preventDefault(); karsilamaKapat(); }
      return;
    }
    if (buyukAcik()) {
      if (e.key === "Escape") { e.preventDefault(); buyukKapat(); }
      else if (e.key === "ArrowLeft") { e.preventDefault(); buyukGit(-1); }
      else if (e.key === "ArrowRight") { e.preventDefault(); buyukGit(1); }
      else if (e.key === " ") { e.preventDefault(); secDegistir(sira[buyukIdx].i); }
      else if (e.key === "k" || e.key === "K") { e.preventDefault(); kapakDegistir(sira[buyukIdx].i); }
      return;
    }
    if (yazma) return;
    if (e.altKey && e.key === "ArrowDown") { e.preventDefault(); projeGit(1); }
    else if (e.altKey && e.key === "ArrowUp") { e.preventDefault(); projeGit(-1); }
    else if (e.key === "?") { e.preventDefault(); karsilamaAc(); }
  });

  $("#disaAktarDugme").addEventListener("click", disaAktar);
  $("#iceAktarDugme").addEventListener("click", () => $("#iceAktarDosya").click());
  $("#iceAktarDosya").addEventListener("change", (e) => {
    if (e.target.files[0]) iceAktar(e.target.files[0]);
    e.target.value = "";
  });
  $("#yardimDugme").addEventListener("click", karsilamaAc);
  $("#karsilamaTamam").addEventListener("click", karsilamaKapat);

  // ------------------------------------------------------------ başlat
  $("#paketBilgi").textContent = `${tr(K.projeler.length)} proje · ${tr(K.toplam)} fotoğraf · paket ${K.paket}`;
  projeListesiCiz();
  ustGuncelle();
  kayitDurumuGoster();
  const ilk = (durum.acikProje && projeByKod.has(durum.acikProje) && durum.acikProje)
    || (K.projeler.find((p) => !projeSayilari(p.kod).d) || K.projeler[0]).kod;
  projeAc(ilk);
  if (!kayitli.sonKayit) karsilamaAc();
  if (!depoCalisiyor) bildir("Bu tarayıcı otomatik kaydı engelliyor. Sık sık Dışa Aktar'a basın.", true);
  else if (tasimaBildirimi) bildir(tasimaBildirimi);
})();
