"""Kaynak (Projeler) anlık görüntüsü: dokunulmadığını kanıtlamak için.

  python kaynak_anlik.py --al once          → data/kaynak_anlik_once.tsv
  python kaynak_anlik.py --karsilastir once → farkları yazar, fark varsa çıkış kodu 2
"""
import argparse
import os
import sys
from pathlib import Path

from ortak import DATA, KAYNAK, uzun


def tara(kaynak: Path) -> dict:
    kok = uzun(kaynak)
    sonuc = {}
    for dp, dn, fn in os.walk(kok):
        for f in fn:
            tam = os.path.join(dp, f)
            st = os.stat(tam)
            sonuc[os.path.relpath(tam, kok)] = (st.st_size, st.st_mtime_ns)
    return sonuc


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--kaynak", default=str(KAYNAK))
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--al")
    g.add_argument("--karsilastir")
    a = ap.parse_args()
    simdi = tara(Path(a.kaynak))
    if a.al:
        p = DATA / f"kaynak_anlik_{a.al}.tsv"
        p.parent.mkdir(parents=True, exist_ok=True)
        with open(p, "w", encoding="utf-8") as f:
            for k in sorted(simdi):
                f.write(f"{k}\t{simdi[k][0]}\t{simdi[k][1]}\n")
        print(f"{len(simdi)} dosya, {sum(v[0] for v in simdi.values()) / 2**20:.0f} MB → {p.name}")
        return
    eski = {}
    with open(DATA / f"kaynak_anlik_{a.karsilastir}.tsv", encoding="utf-8") as f:
        for satir in f:
            k, b, m = satir.rstrip("\n").split("\t")
            eski[k] = (int(b), int(m))
    eksik = sorted(set(eski) - set(simdi))
    yeni = sorted(set(simdi) - set(eski))
    degisen = sorted(k for k in set(eski) & set(simdi) if eski[k] != simdi[k])
    print(f"önce {len(eski)} · şimdi {len(simdi)} · silinen {len(eksik)} · eklenen {len(yeni)} · değişen {len(degisen)}")
    for baslik, liste in (("SİLİNEN", eksik), ("EKLENEN", yeni), ("DEĞİŞEN", degisen)):
        for k in liste[:20]:
            print(f"  {baslik}: {k}")
    sys.exit(2 if (eksik or yeni or degisen) else 0)


if __name__ == "__main__":
    main()
