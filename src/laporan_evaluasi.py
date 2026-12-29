"""Rekap jam WITA, termasuk jadwal yang hilang."""
import sys,calendar
from datetime import datetime,timedelta
from ambil_data import ROOT,WITA,baca_csv,jam
from kalibrasi import pasangan
from statistics import mean

def susun(bulan,logs,alat,now=None):
    now=now or datetime.now(WITA)
    t=datetime.strptime(bulan,"%Y-%m").replace(tzinfo=WITA)
    akhir=t+timedelta(days=calendar.monthrange(t.year,t.month)[1])
    n=max(0,int((min(akhir,now)-t).total_seconds()//3600))
    slot={jam(t+timedelta(hours=i)) for i in range(n)}
    entri=[r for r in logs if r["jam_data"] in slot]
    hasil={}
    for r in entri:
        k=r["jam_data"]
        if k not in hasil or hasil[k]["status"]!="LOLOS":
            hasil[k]=r
    ok=[r for r in hasil.values() if r["status"]=="LOLOS"]
    ukur=[r for r in hasil.values() if r["sel_valid"]!=""]
    def rasio(a,b):
        return f"{a}/{b} ({100*a/b:.2f}%)" if b else "Belum dapat dihitung"
    def jumlah(k):
        v=[int(r[k]) for r in hasil.values() if r[k]!=""]
        return str(sum(v))+" pada "+str(len(v))+" jam diperiksa" if v else "Belum diperiksa"
    pas=[v for k,v in pasangan(alat,bulan) if jam(k[2]) in slot]
    akurasi="Belum ada pasangan PM2.5 yang valid"
    if pas:
        e=[x-y for x,y in pas]
        akurasi=f"n={len(e)}, MAE {mean(map(abs,e)):.2f}, RMSE {mean(x*x for x in e)**.5:.2f}, bias model − alat {mean(e):+.2f} µg/m³"
    status="Periode selesai" if now>=akhir else "Sementara, hanya jam yang telah selesai"
    return f"""# Evaluasi pemanfaatan data kualitas udara Berau · {bulan}

Draf untuk pemeriksaan Walidata • {status} • WITA

**Estimasi CAMS global sekitar 45 km melalui Open-Meteo.** Angka kampung bukan pengukuran lokal. HC tidak tersedia. Asap karhutla lokal bisa terlewat. Utamakan hasil DLHK Berau saat darurat. Sensor waktu nyata belum terhubung.

{"Belum ada data log operasional. Kinerja belum dapat dinilai." if not hasil else "Sumber perhitungan ialah data/mutu/log_qa.csv. Setiap jam dihitung sekali, memakai keberhasilan pertama atau kegagalan terakhir."}

|Ukuran|Hasil|
|---|---|
|Jam terjadwal tanpa log|{"%d dari %d"%(n-len(hasil),n) if hasil else "Belum dinilai"}|
|Eksekusi tambahan pada jam sama|{len(entri)-len(hasil) if hasil else "Belum dinilai"}|
|Ketersediaan keluaran lolos per jam terjadwal|{rasio(len(ok),n) if hasil else "Belum dinilai"}|
|Kelengkapan wilayah pada respons yang bisa diperiksa|{rasio(sum(int(r['wilayah_valid']) for r in ukur),110*len(ukur))}|
|Kelengkapan nilai per jam × parameter × wilayah|{rasio(sum(int(r['sel_valid']) for r in ukur),15840*len(ukur))}|
|Selesai ≤60 menit sejak jam data, dari jam lolos|{rasio(sum(0<=float(r['menit'])<=60 for r in ok),len(ok))}|
|Anomali rata-rata PM2.5 > 105% PM10, wilayah-jam|{jumlah('anomali')}|
|Kode berulang|{jumlah('duplikasi_kode')}|
|Waktu berulang pada seri API|{jumlah('duplikasi_jam')}|
|Akurasi terhadap alat DLHK|{akurasi}|

Ketersediaan mengukur proses lokal hingga penulisan berkas. Cek terpisah waktu tayang GitHub, Sheets dan CKAN. Penyebut mencakup awal bulan walau sistem baru dipasang di tengah bulan. Jam tanpa log belum tentu gangguan API.

## Tindak lanjut

- Operator menelusuri jam hilang, terlambat dan ditahan pada riwayat Actions. Cocokkan waktu publikasi tiap kanal.
- Statistisi memeriksa kode anomali dan perbedaan alat bersama DLHK sebelum menyimpulkan akurasi. Lampirkan berita acara bila tersedia.
- Catat temuan, penyebab, pemilik, tenggat, bukti perbaikan dan verifikasi ulang pada register insiden.

Penyusun ______ • Pemeriksa ______ • Tanggal ______ • Persetujuan ______
"""

if __name__=="__main__":
    now=datetime.now(WITA)
    bulan=sys.argv[1] if len(sys.argv)>1 else (now.replace(day=1)-timedelta(days=1)).strftime("%Y-%m")
    p=ROOT/"data/mutu/log_qa.csv"
    txt=susun(bulan,baca_csv(p) if p.exists() else [],baca_csv(ROOT/"data/validasi/pengukuran_dlhk.csv"),now)
    out=ROOT/"docs/evaluasi"/(bulan+".md")
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(txt,encoding="utf8")
    print(out)

