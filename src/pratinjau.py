"""Buat HTML SIMULASI tanpa menulis data operasional."""
import json,math,sys
from datetime import datetime,timedelta
from pathlib import Path
import ambil_data as a

def contoh():
    ref=a.ROOT/"data/referensi"
    w=a.baca_csv(ref/"wilayah_berau.csv")
    t=datetime(2026,1,1,10)
    times=[a.jam(t+timedelta(hours=i)) for i in range(-23,49)]
    res=[]
    for x in w:
        lat,lon=float(x["lat"]),float(x["lng"])
        seri={k:[v]*72 for k,v in zip(a.PARAM.values(),[0,123,420,18,9,44])}
        seri["pm2_5"]=[round(7+81*(.5+.5*math.sin(4*lat+3*lon+i/30)),2) for i in range(72)]
        seri["pm10"]=[v*1.32 for v in seri["pm2_5"]]
        res.append({"hourly":{"time":times,**seri}})
    data=a.proses(w,res,t)[:4]
    for b in data[0]+data[1]+[data[2]]+data[3]:
        b["sumber"]="SIMULASI"
    return data

if __name__=="__main__":
    html=(a.ROOT/"dashboard/index.html").read_text(encoding="utf8")
    geo=(a.ROOT/"data/referensi/batas_berau.geojson").read_text(encoding="utf8")
    import re
    html=re.sub(r"<img [^>]*>","",html).replace("<title>","<title>SIMULASI · ")
    html=html.replace("<script>","<script>window.GEO="+geo+";window.SIMULASI="+json.dumps(contoh())+";")
    Path(sys.argv[1] if len(sys.argv)>1 else "Pratinjau-SIMULASI.html").write_text(html,encoding="utf8")

