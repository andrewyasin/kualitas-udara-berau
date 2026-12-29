"""Eksperimen lokal PM2.5, satu titik per model, tanpa mengubah keluaran publik."""
from datetime import datetime
from statistics import mean
from itertools import groupby
from ambil_data import ROOT, baca_csv, valid

def pasangan(rows,bulan=""):
    kode={r["kode"] for r in baca_csv(ROOT/"data/referensi/wilayah_berau.csv")}
    d={}
    for r in rows:
        try:
            t=datetime.strptime(r["tanggal"]+" "+r["jam_mulai_wita"],"%Y-%m-%d %H:%M")
            x,y=float(r["pm2_5_model"]),float(r["pm2_5_alat"])
            if t.minute or not valid(x) or not valid(y) or r["kode_wilayah"] not in kode:
                continue
            if r["satuan"] not in ("ug/m3","µg/m³") or not r["lokasi"].strip() or not r["tanggal"].startswith(bulan):
                continue
            key=(r["kode_wilayah"],r["lokasi"].strip().casefold(),t)
            d[key]=None if key in d else (x,y)
        except (ValueError,KeyError,TypeError):
            continue
    return [(k,v) for k,v in sorted(d.items()) if v is not None]

def regresi(data):
    x,y=zip(*data)
    mx,my=mean(x),mean(y)
    s=sum((i-mx)**2 for i in x)
    if s==0:
        raise ValueError("Prediktor konstan")
    b=sum((i-mx)*(j-my) for i,j in data)/s
    return my-b*mx,b

def evaluasi(data):
    if len(data)<30:
        return {"status":"Belum 30 pasangan"}
    awal=len(data)//2
    galat=[]
    for i in range(3):
        lo=awal+(len(data)-awal)*i//3
        hi=awal+(len(data)-awal)*(i+1)//3
        try:
            a,b=regresi(data[:lo])
        except ValueError:
            return {"status":"Variasi tidak cukup"}
        galat.extend((abs(x-y),abs(max(0,a+b*x)-y)) for x,y in data[lo:hi])
    m,k=map(mean,zip(*galat))
    a,b=regresi(data)
    return dict(n=len(data),n_uji=len(galat),mae_awal=m,mae_koreksi=k,a=a,b=b,
                status="Kandidat untuk telaah DLHK" if k<m and b>0 else "Pertahankan model mentah")

if __name__=="__main__":
    rows=pasangan(baca_csv(ROOT/"data/validasi/pengukuran_dlhk.csv"))
    if not rows:
        print("Belum ada pasangan valid")
    for key,g in groupby(rows,lambda v:v[0][:2]):
        print(key,evaluasi([v for _,v in g]))

