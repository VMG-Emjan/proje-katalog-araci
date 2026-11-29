"""En büyük N projenin FİNAL fotoğraflarını tek sayfalık yerel galeriye dizer: cikti/galeri-en-buyuk-10.html
Önizlemeler Katalog Seçim paketinden (img/k 480 px, img/b 1152 px); tıklanınca büyük görünüm, işaretleme ve yol kopyalama.
"""
import base64
import json
import sys

import final_siralama
import ortak

PAKET = ortak.CALISMA / "Katalog" / "Dağıtım" / "Katalog Seçim" / "img"


def gom(kimlik):
    """480 px önizlemeyi data URI olarak gömer (sayfa tek dosya, her yerde açılır)."""
    yol = PAKET / "k" / f"{kimlik}.webp"
    return "data:image/webp;base64," + base64.b64encode(yol.read_bytes()).decode() if yol.exists() else ""


def kullanilan_idler():
    ids = set()
    for ad in ("gorsel_secimi.json", "tanitim_gorsel_secimi.json"):
        for v in ortak.oku_json(ortak.VERI / ad).values():
            if isinstance(v, dict) and "id" in v:
                ids.add(v["id"])
    return ids


def uret(n=10):
    env = ortak.envanter()
    final = ortak.final_secim()
    kullan = kullanilan_idler()
    projeler = [r for r in final_siralama.satirlar() if r["alan"]][:n]
    veri = []
    for sira, p in enumerate(projeler, 1):
        rs = [env[i] for i in final[p["kod"]]["secilen"] if i in env]
        rs.sort(key=ortak.puan, reverse=True)
        veri.append({
            "sira": sira, "kod": p["kod"], "ad": p["kunye"], "isveren": p["isveren"], "alan": p["alan"],
            "foto": [{"id": r["id"], "w": r["w"], "h": r["h"], "drone": bool(ortak.drone_mu(r) or "DRON" in r["yol"].upper()),
                      "bulanik": "bulanik" in r["bayrak"], "kullanildi": r["id"] in kullan,
                      "yol": str(ortak.kaynak_yol(r)),
                      "k": gom(r["id"])} for r in rs],
        })
    goreli = PAKET.as_uri()                          # tam file:/// adres: sayfa nereye kopyalanırsa kopyalansın çalışır
    sayfa = SABLON.replace("__VERI__", json.dumps(veri, ensure_ascii=False)).replace("__IMG__", goreli)
    hedef = ortak.CIKTI / "galeri-en-buyuk-10.html"
    hedef.write_text(sayfa, encoding="utf-8")
    return hedef, veri


SABLON = r"""<!doctype html><html lang="tr"><head><meta charset="utf-8">
<title>En büyük 10 proje — FİNAL fotoğrafları</title>
<link rel="stylesheet" href="../sablon/fonts/fonts.css">
<style>
:root{--k:#4A5A6A;--kk:#3A4754;--m:#141414;--m2:#3B3B38;--g:#6B6A65;--c:#D3CFC6;--p:#F2F0EB;--p2:#E8E5DE}
*{box-sizing:border-box;margin:0}
body{font-family:Archivo,system-ui,sans-serif;background:var(--p);color:var(--m);padding:0 16px 90px}
header.ana{position:sticky;top:0;z-index:5;background:var(--p);border-bottom:2px solid var(--m);padding:14px 0 10px;display:flex;gap:18px;align-items:flex-end;flex-wrap:wrap}
h1{font-stretch:72%;font-weight:800;text-transform:uppercase;font-size:28px;line-height:.95}
.mono{font-family:"IBM Plex Mono",monospace;font-size:11px;letter-spacing:.08em;text-transform:uppercase;color:var(--g)}
nav{display:flex;gap:6px;flex-wrap:wrap;margin-left:auto}
nav a{font-family:"IBM Plex Mono",monospace;font-size:11px;text-decoration:none;color:var(--m);border:1px solid var(--m);padding:3px 7px}
nav a:hover{background:var(--m);color:var(--p)}
.filtre{display:flex;gap:12px;font-family:"IBM Plex Mono",monospace;font-size:11px;text-transform:uppercase}
section{margin-top:34px}
.pb{display:flex;align-items:baseline;gap:14px;border-bottom:1px solid var(--m);padding-bottom:6px;flex-wrap:wrap}
.pb .no{font-family:"IBM Plex Mono",monospace;color:var(--kk);font-weight:600}
.pb h2{font-stretch:72%;font-weight:800;text-transform:uppercase;font-size:24px}
.pb .alan{margin-left:auto;font-stretch:72%;font-weight:800;font-size:24px}
.pb .alan small{font-size:13px}
.izgara{display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:8px;margin-top:10px}
.kart{position:relative;background:var(--p2);cursor:zoom-in;aspect-ratio:4/3;overflow:hidden;outline:0 solid var(--k)}
.kart img{width:100%;height:100%;object-fit:cover;display:block}
.kart.sec{outline:4px solid var(--k);outline-offset:-4px}
.rozet{position:absolute;left:4px;bottom:4px;display:flex;gap:3px;flex-wrap:wrap}
.rozet span{font-family:"IBM Plex Mono",monospace;font-size:10px;background:rgba(242,240,235,.92);padding:1px 4px}
.rozet .d{background:var(--m);color:var(--p)} .rozet .u{background:var(--k);color:#fff} .rozet .b{background:#f4c542}
.isaret{position:absolute;right:5px;top:5px;width:24px;height:24px;border:2px solid #fff;background:rgba(20,20,20,.35);cursor:pointer;display:grid;place-items:center;color:#fff;font-weight:700}
.kart.sec .isaret{background:var(--k);border-color:var(--k)}
.gizli{display:none!important}
#alt{position:fixed;left:0;right:0;bottom:0;background:var(--m);color:var(--p);padding:10px 16px;display:flex;gap:12px;align-items:center;font-size:14px;z-index:6;flex-wrap:wrap}
#alt button{font-family:"IBM Plex Mono",monospace;font-size:12px;background:var(--k);color:#fff;border:0;padding:7px 12px;cursor:pointer}
#alt button.ikincil{background:transparent;border:1px solid #888}
#kutu{position:fixed;inset:0;background:rgba(10,10,10,.93);z-index:10;display:none;flex-direction:column;align-items:center;justify-content:center;padding:20px}
#kutu.ac{display:flex}
#kutu img{max-width:100%;max-height:calc(100vh - 110px);object-fit:contain}
#kutu .bilgi{color:#ddd;font-family:"IBM Plex Mono",monospace;font-size:12px;margin-top:10px;text-align:center;word-break:break-all;max-width:1100px}
#kutu .dug{position:absolute;top:50%;font-size:40px;color:#fff;background:none;border:0;cursor:pointer;padding:10px}
#kutu .onc{left:6px} #kutu .son{right:6px} #kutu .kapat{position:absolute;top:10px;right:16px;font-size:28px;color:#fff;background:none;border:0;cursor:pointer}
.not{font-size:12px;color:var(--g);margin-top:8px;max-width:900px;line-height:1.5}
</style></head><body>
<header class="ana"><div><div class="mono">Örnek Yapı · FİNAL seçimi</div><h1>En büyük 10 proje</h1></div>
<div class="filtre"><label><input type="checkbox" id="fDrone"> Yalnız drone</label><label><input type="checkbox" id="fBuyuk"> Yalnız ≥3000 px</label><label><input type="checkbox" id="fSecili"> Yalnız işaretliler</label></div>
<nav id="nav"></nav></header>
<p class="not">Projeler uygulama alanına göre büyükten küçüğe, fotoğraflar her projede kalite puanına göre sıralı. Fotoğrafa tıklayınca büyür (← → ile gezin, <b>boşluk</b> ile işaretle). Sağ üstteki kutu işaretler. Rozetler: <b>DRONE</b> · <b>KATALOGDA</b> (katalog/tanıtımda kullanıldı) · <b>BULANIK</b> · çözünürlük. İşaretler bu tarayıcıda saklanır.</p>
<main id="ana"></main>
<div id="alt"><span id="sayac">0 fotoğraf işaretli</span><button id="kopyala">Seçilenlerin dosya yollarını kopyala</button><button class="ikincil" id="temizle">İşaretleri temizle</button><span id="mesaj" class="mono" style="color:#bbb"></span></div>
<div id="kutu"><button class="kapat" title="Kapat (Esc)">✕</button><button class="dug onc">‹</button><img alt=""><button class="dug son">›</button><div class="bilgi"></div></div>
<script>
const V=__VERI__, IMG="__IMG__";
let sec=new Set(); try{sec=new Set(JSON.parse(localStorage.getItem("galeriSecim")||"[]"))}catch(e){}
const kaydet=()=>{try{localStorage.setItem("galeriSecim",JSON.stringify([...sec]))}catch(e){} guncelle()};
const tum=[]; const ana=document.getElementById("ana"), nav=document.getElementById("nav");
const fmt=n=>n.toLocaleString("tr-TR");
V.forEach(p=>{
  const s=document.createElement("section"); s.id=p.kod;
  s.innerHTML=`<div class="pb"><span class="no">${String(p.sira).padStart(2,"0")}</span><h2>${p.ad}</h2><span class="mono">${p.kod} · ${p.isveren} · ${p.foto.length} fotoğraf</span><span class="alan">${fmt(p.alan)}<small> m²</small></span></div><div class="izgara"></div>`;
  const g=s.querySelector(".izgara");
  p.foto.forEach(f=>{
    f.proje=p; const i=tum.length; tum.push(f);
    const k=document.createElement("div"); k.className="kart"; k.dataset.i=i;
    const src=f.k;
    k.innerHTML=`<img loading="lazy" src="${src}" alt=""><div class="isaret" title="İşaretle">✓</div><div class="rozet">${f.drone?'<span class="d">DRONE</span>':''}${f.kullanildi?'<span class="u">KATALOGDA</span>':''}${f.bulanik?'<span class="b">BULANIK</span>':''}<span>${f.w}×${f.h}</span></div>`;
    k.querySelector(".isaret").onclick=e=>{e.stopPropagation(); degistir(f.id)};
    k.onclick=()=>ac(i);
    f.el=k; g.appendChild(k);
  });
  ana.appendChild(s);
  nav.insertAdjacentHTML("beforeend",`<a href="#${p.kod}">${String(p.sira).padStart(2,"0")} ${p.ad.split(" ").slice(0,2).join(" ")}</a>`);
});
function degistir(id){sec.has(id)?sec.delete(id):sec.add(id); kaydet()}
function guncelle(){
  const fd=fDrone.checked, fb=fBuyuk.checked, fs=fSecili.checked;
  tum.forEach(f=>{f.el.classList.toggle("sec",sec.has(f.id)); f.el.classList.toggle("gizli",(fd&&!f.drone)||(fb&&Math.max(f.w,f.h)<3000)||(fs&&!sec.has(f.id)))});
  document.getElementById("sayac").textContent=`${sec.size} fotoğraf işaretli`;
}
[fDrone,fBuyuk,fSecili].forEach(x=>x.onchange=guncelle);
const kutu=document.getElementById("kutu"), kimg=kutu.querySelector("img"), kbil=kutu.querySelector(".bilgi"); let aktif=-1;
function gorunen(){return tum.map((f,i)=>i).filter(i=>!tum[i].el.classList.contains("gizli"))}
function ac(i){aktif=i; const f=tum[i]; kimg.onerror=()=>{kimg.onerror=null; kimg.src=f.k}; kimg.src=`${IMG}/b/${f.id}.webp`; kbil.innerHTML=`<b>${f.proje.ad}</b> · ${f.w}×${f.h}${f.drone?" · DRONE":""}${sec.has(f.id)?" · <span style='color:#8A97A5'>İŞARETLİ</span>":""}<br>${f.yol}`; kutu.classList.add("ac")}
function git(d){const g=gorunen(); let j=g.indexOf(aktif); if(j<0) j=0; j=(j+d+g.length)%g.length; ac(g[j])}
kutu.querySelector(".onc").onclick=e=>{e.stopPropagation();git(-1)}; kutu.querySelector(".son").onclick=e=>{e.stopPropagation();git(1)};
kutu.querySelector(".kapat").onclick=()=>kutu.classList.remove("ac"); kutu.onclick=e=>{if(e.target===kutu)kutu.classList.remove("ac")};
document.addEventListener("keydown",e=>{if(!kutu.classList.contains("ac"))return; if(e.key==="Escape")kutu.classList.remove("ac"); if(e.key==="ArrowRight")git(1); if(e.key==="ArrowLeft")git(-1); if(e.key===" "){e.preventDefault(); degistir(tum[aktif].id); ac(aktif)}});
document.getElementById("kopyala").onclick=async()=>{
  const satir=tum.filter(f=>sec.has(f.id)).map(f=>`${f.proje.kod}\t${f.id}\t${f.yol}`).join("\n");
  const m=document.getElementById("mesaj");
  try{await navigator.clipboard.writeText(satir); m.textContent="Kopyalandı — sohbete yapıştırabilirsin."}catch(e){m.textContent="Kopyalanamadı; aşağıdaki pencereden kopyala."; prompt("Seçilenler:",satir)}
};
document.getElementById("temizle").onclick=()=>{if(confirm("Tüm işaretler silinsin mi?")){sec.clear();kaydet()}};
guncelle();
</script></body></html>"""


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    hedef, veri = uret(n)
    print(hedef)
    for p in veri:
        print(p["sira"], p["kod"], p["ad"], p["alan"], len(p["foto"]), "önizlemesi eksik:", sum(1 for f in p["foto"] if not f["k"]))
