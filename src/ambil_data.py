"""Ambil data kualitas udara (Open-Meteo / model CAMS), hitung ISPU per kampung/kelurahan,
kecamatan, dan kabupaten, lalu catat mutu data. Hanya memakai pustaka standar Python."""
import csv, json, time, urllib.parse, urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path
import ispu, math, shutil, tempfile, os

ROOT = Path(__file__).resolve().parents[1]
WITA = timezone(timedelta(hours=8))
API = "https://air-quality-api.open-meteo.com/v1/air-quality"
PARAM = {"pm2_5": "pm2_5", "pm10": "pm10", "co": "carbon_monoxide", "no2": "nitrogen_dioxide",
         "so2": "sulphur_dioxide", "o3": "ozone"}
MIN_JAM = 18  # 75% dari 24 jam
SUMBER = "Model CAMS (Copernicus) via Open-Meteo"

def baca_csv(p):
    with open(p, encoding="utf-8") as f:
        return list(csv.DictReader(f))

def tulis_csv(p, baris, mode="w"):
    if not baris:
        return
    p.parent.mkdir(parents=True, exist_ok=True)
    baru = mode == "w" or not p.exists()
    with open(p, mode, newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(baris[0]))
        if baru:
            w.writeheader()
        w.writerows(baris)

def unduh(wilayah, ukuran=50):
    hasil = []
    for i in range(0, len(wilayah), ukuran):
        g = wilayah[i:i+ukuran]
        q = urllib.parse.urlencode({
            "latitude": ",".join(r["lat"] for r in g), "longitude": ",".join(r["lng"] for r in g),
            "hourly": ",".join(PARAM.values()), "past_days": 2, "forecast_days": 3,
            "timezone": "Asia/Makassar"}, safe=",")
        for coba in range(3):
            try:
                with urllib.request.urlopen(f"{API}?{q}", timeout=60) as r:
                    d = json.load(r)
                break
            except Exception:
                if coba == 2:
                    raise
                time.sleep(10 * (coba + 1))
        d = d if isinstance(d, list) else [d]
        if len(d) != len(g):
            raise RuntimeError(f"API mengembalikan {len(d)} lokasi, diminta {len(g)}")
        if any(x.get("location_id", j) != j for j,x in enumerate(d)):
            raise ValueError("Urutan lokasi API")
        hasil += d
    return hasil

def rekam(kunci, waktu, kons):
    h = (ispu.hitung(kons) if lengkap(kons) else None) or dict(ispu="", kategori="Tidak ada data", warna="#BDBDBD", parameter_kritis="", saran="")
    angka = {p: ("" if kons.get(p) is None else round(kons[p], 2)) for p in PARAM}
    return {**kunci, "waktu_wita": waktu, **h, **{f"{p}_24j": v for p, v in angka.items()}, "sumber": SUMBER}

def rerata(daftar):
    out = {}
    for p in PARAM:
        v = [d[p] for d in daftar if d.get(p) is not None]
        out[p] = sum(v) / len(v) if v else None
    return out

HORIZON = (0, 6, 12, 24, 48)

def valid(x):
    return type(x) in (int, float) and math.isfinite(x) and x >= 0

def lengkap(c):
    return all(valid(c.get(p)) for p in PARAM)

def jam(t):
    return t.strftime("%Y-%m-%dT%H:00")

def referensi(w):
    return (len(w)==110 and len({x["kode"] for x in w})==110
            and len({x["kode_kecamatan"] for x in w})==13
            and sum(x["jenis"]=="Kelurahan" for x in w)==10
            and sum(x["jenis"]=="Kampung" for x in w)==100)

def proses(wilayah, respons, sekarang):
    if len(wilayah)!=len(respons) or not referensi(wilayah):
        raise ValueError("Jumlah lokasi atau referensi salah")
    data, grup, anomali, duplikat, sel = [], {}, [], 0, 0
    for w,r in zip(wilayah,respons):
        h=r["hourly"]
        t=h["time"]
        duplikat += len(t)-len(set(t))
        idx={v:i for i,v in enumerate(t)}
        if r.get("utc_offset_seconds",28800)!=28800:
            raise ValueError("Zona waktu")
        if "hourly_units" in r and any(r["hourly_units"].get(k,"").replace("μ","µ")!="µg/m³" for k in PARAM.values()):
            raise ValueError("Satuan")
        if jam(sekarang) not in idx or len(idx)!=len(t):
            idx={}
        seri={}
        for n in HORIZON:
            akhir=sekarang+timedelta(hours=n)
            pos=[idx.get(jam(akhir-timedelta(hours=j))) for j in range(24)]
            c={}
            for p,k in PARAM.items():
                a=h.get(k) or []
                v=[a[i] for i in pos if i is not None and i<len(a) and valid(a[i])]
                if not n:
                    sel+=len(v)
                c[p]=math.fsum(v)/len(v) if len(v)>=MIN_JAM else None
            seri[n]=c
        if lengkap(seri[0]) and seri[0]["pm2_5"]>1.05*seri[0]["pm10"]:
            anomali.append(w["kode"])
        grup.setdefault((w["kode_kecamatan"],w["kecamatan"]),[]).append(len(data))
        data.append(seri)

    prak=[]
    for n in HORIZON:
        waktu=jam(sekarang+timedelta(hours=n))
        desa=[rekam({**w,"lokasi_peta":w["lat"]+","+w["lng"]},waktu,s[n]) for w,s in zip(wilayah,data)]
        def agregat(key,ids):
            ok=[i for i in ids if lengkap(data[i][n])]
            c=rerata([data[i][n] for i in ok]) if len(ok)*4>=3*len(ids) else {}
            return dict(**rekam(key,waktu,c),wilayah_valid=len(ok),jumlah_kampung_kelurahan=len(ids),
                        ispu_tertinggi=max((desa[i]["ispu"] for i in ok),default=""))
        kec=[agregat(dict(kode=k,kecamatan=v),ids) for (k,v),ids in grup.items()]
        kab=agregat(dict(kode="64.03",kabupaten="Berau"),range(len(data)))
        if not n:
            kini=(desa,kec,kab)
        else:
            for b in desa+kec+[kab]:
                prak.append(dict(jam_asal=jam(sekarang),jam_ke_depan=n,kode=b["kode"],
                                 nama=b.get("nama",b.get("kecamatan","Berau")),kecamatan=b.get("kecamatan",""),
                                 **{k:b[k] for k in ("waktu_wita","ispu","kategori","warna","parameter_kritis","saran","sumber",*[p+"_24j" for p in PARAM])}))
    jumlah=kini[2]["wilayah_valid"]
    mutu=dict(wilayah_valid=jumlah,kelengkapan_persen=round(100*jumlah/110,3),
              sel_valid=sel,anomali=len(anomali),kode_anomali="|".join(anomali),duplikasi_jam=duplikat,
              sel_grid_unik=len({(r.get("latitude"),r.get("longitude")) for r in respons}))
    return *kini, prak, mutu

def gabung(path,rows,kunci):
    lama=baca_csv(path) if path.exists() else []
    d={tuple(str(r[k]) for k in kunci):r for r in lama+rows}
    tulis_csv(path,[d[k] for k in sorted(d)])

# Titik representatif dalam poligon asli dan sederhana untuk 8 centroid luar.
# Pertahankan koordinat referensi asli di CSV sumber untuk audit.
TITIK_DALAM = {
  "64.03.03.2001": [
    1.88276,
    117.40113
  ],
  "64.03.07.2001": [
    2.11981,
    117.82701
  ],
  "64.03.07.2004": [
    2.34935,
    118.21586
  ],
  "64.03.11.2002": [
    2.16149,
    118.52744
  ],
  "64.03.11.2004": [
    2.26774,
    118.56509
  ],
  "64.03.12.2003": [
    1.321,
    118.37385
  ],
  "64.03.12.2004": [
    1.30428,
    118.41608
  ],
  "64.03.12.2006": [
    1.51555,
    118.90444
  ]
}

def jalankan(base,now,fetch=unduh,selesai=None):
    log=base/"mutu/log_qa.csv"
    q=dict(jam_data=jam(now),waktu_proses="",status="GAGAL",alasan="",wilayah_valid="",kelengkapan_persen="",
           sel_valid="",anomali="",kode_anomali="",duplikasi_jam="",duplikasi_kode="",sel_grid_unik="",menit="")
    try:
        w=baca_csv(base/"referensi/wilayah_berau.csv")
        q["duplikasi_kode"]=len(w)-len(set(x["kode"] for x in w))
        if not referensi(w):
            raise ValueError("Referensi wilayah")
        for row in w:
            if row["kode"] in TITIK_DALAM:
                row["lat"],row["lng"]=map(str,TITIK_DALAM[row["kode"]])
        respons=fetch(w)
        desa,kec,kab,prak,m=proses(w,respons,now)
        q.update(m)
        if m["wilayah_valid"]<83 or m["sel_valid"]<11880:
            q.update(status="DITAHAN",alasan="Kelengkapan di bawah 75%")
        else:
            t=base/"terkini"
            if (t/"kabupaten.csv").exists() and baca_csv(t/"kabupaten.csv")[0]["waktu_wita"]>jam(now):
                raise ValueError("Jam mundur")
            with tempfile.TemporaryDirectory(dir=base) as tmp:
                stage=Path(tmp)
                for nama,rows in zip(("kampung_kelurahan","kecamatan","kabupaten","prakiraan"),(desa,kec,[kab],prak)):
                    tulis_csv(stage/(nama+".csv"),rows)
                (stage/"web.json").write_text(json.dumps([desa,kec,kab,prak],ensure_ascii=False),encoding="utf8")
                hist=base/f"riwayat/{now:%Y-%m-%d}.csv"
                if hist.exists():
                    shutil.copyfile(hist,stage/hist.name)
                gabung(stage/hist.name,[{k:b[k] for k in ("waktu_wita","kode","ispu","kategori","parameter_kritis",*[p+"_24j" for p in PARAM])} for b in desa+kec+[kab]],("waktu_wita","kode"))
                raw=base/f"per_jam/{now:%Y-%m-%d}.csv"
                if raw.exists():
                    shutil.copyfile(raw,stage/"jam.csv")
                mentah=[]
                for x,r in zip(w,respons):
                    h=r["hourly"]
                    i=h["time"].index(jam(now)) if len(h["time"])==len(set(h["time"])) and jam(now) in h["time"] else -1
                    row=dict(waktu_wita=jam(now),kode=x["kode"],lat_grid=r.get("latitude"),lng_grid=r.get("longitude"))
                    for parameter,key in PARAM.items():
                        seq=h.get(key) or []
                        row[parameter]=seq[i] if 0<=i<len(seq) and valid(seq[i]) else ""
                    mentah.append(row)
                gabung(stage/"jam.csv",mentah,("waktu_wita","kode"))
                raw.parent.mkdir(exist_ok=True)
                hist.parent.mkdir(exist_ok=True)
                t.mkdir(exist_ok=True)
                for p in stage.iterdir():
                    os.replace(p,raw if p.name=="jam.csv" else hist if p.name==hist.name else t/p.name)
            q["status"]="LOLOS"
    except Exception as e:
        q["alasan"]=type(e).__name__+" "+str(e)[:160]
    akhir=selesai or datetime.now(WITA)
    q["waktu_proses"]=akhir.isoformat(timespec="seconds")
    q["menit"]=round((akhir-now.replace(minute=0,second=0,microsecond=0)).total_seconds()/60,2)
    tulis_csv(log,[q],"a")
    print(json.dumps(q))
    return q["status"]=="LOLOS"

if __name__=="__main__":
    raise SystemExit(0 if jalankan(ROOT/"data",datetime.now(WITA)) else 1)

