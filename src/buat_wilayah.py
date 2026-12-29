"""Membentuk data referensi wilayah Berau dari repo cahyadsn/wilayah & wilayah_boundaries (MIT).
Pakai: python src/buat_wilayah.py <wilayah.sql> <wilayah_boundaries_kel_64.03.sql>"""
import csv, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def sederhanakan(titik, tol):
    """Douglas-Peucker (iteratif)."""
    if len(titik) < 5:
        return titik
    simpan = {0, len(titik) - 1}
    tumpuk = [(0, len(titik) - 1)]
    while tumpuk:
        a, b = tumpuk.pop()
        (x1, y1), (x2, y2) = titik[a], titik[b]
        dx, dy = x2 - x1, y2 - y1
        p = (dx * dx + dy * dy) ** 0.5
        jmax, imax = 0, None
        for i in range(a + 1, b):
            x, y = titik[i]
            j = abs(dy * x - dx * y + x2 * y1 - y2 * x1) / p if p else ((x - x1) ** 2 + (y - y1) ** 2) ** 0.5
            if j > jmax:
                jmax, imax = j, i
        if imax is not None and jmax > tol:
            simpan.add(imax)
            tumpuk += [(a, imax), (imax, b)]
    return [titik[i] for i in sorted(simpan)]

def main(sql_wilayah, sql_batas):
    nama = dict(re.findall(r"\('(64\.03(?:\.\d+)*)','((?:[^']|'')*)'\)", Path(sql_wilayah).read_text(encoding="utf-8")))
    nama={k:v.replace(chr(39)*2,chr(39)) for k,v in nama.items()}
    baris, fitur = [], []
    pola = r"\('(64\.03\.\d\d\.\d{4})','((?:[^']|'')*)',(-?[\d.]+),(-?[\d.]+),'(\[.*?\])'"
    for kode, _, lat, lng, path in re.findall(pola, Path(sql_batas).read_text(encoding="utf-8"), re.S):
        kec = kode[:8]
        jenis = "Kelurahan" if kode.split(".")[3].startswith("1") else "Kampung"
        baris.append(dict(kode=kode, nama=nama[kode], jenis=jenis, kode_kecamatan=kec,
                          kecamatan=nama[kec], lat=round(float(lat), 5), lng=round(float(lng), 5)))
        cincin = []
        def kumpul(o):
            if o and isinstance(o[0][0], (int, float)):
                s = sederhanakan(o, 0.003)
                if len(s) < 4:
                    s = o
                if len(s) >= 4:
                    cincin.append([[round(x, 4), round(y, 4)] for y, x in s])  # sumber [lat,lng] -> GeoJSON [lng,lat]
            else:
                for i in o:
                    kumpul(i)
        kumpul(json.loads(path))
        fitur.append({"type": "Feature", "properties": {"kode": kode, "nama": nama[kode]},
                      "geometry": {"type": "MultiPolygon", "coordinates": [[c] for c in cincin]}})
    baris.sort(key=lambda r: r["kode"])
    if len(set(r["kode"] for r in baris)) != 110 or len(baris) != 110:
        raise ValueError("Referensi tidak lengkap")
    out = ROOT / "data/referensi"
    with open(out / "wilayah_berau.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(baris[0]))
        w.writeheader()
        w.writerows(baris)
    (out / "batas_berau.geojson").write_text(json.dumps({"type": "FeatureCollection", "features": fitur}, separators=(",", ":")))
    print(len(baris), "kampung/kelurahan;", len({r['kode_kecamatan'] for r in baris}), "kecamatan")

if __name__ == "__main__":
    main(*sys.argv[1:])
