"""SIMULASI. Seluruh berkas uji ditulis dalam direktori sementara."""
import sys, unittest, tempfile, shutil, json
from datetime import datetime,timedelta
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
import ambil_data as a, kalibrasi as ml, laporan_evaluasi as le, ispu

class Operasi(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base=Path(tmp.name)
        shutil.copytree(a.ROOT/"data/referensi",self.base/"referensi")
        self.t=datetime(2026,1,1,0,17,tzinfo=a.WITA)
        self.w=a.baca_csv(self.base/"referensi/wilayah_berau.csv")

    def api(self,w,bad=0):
        t=[a.jam(self.t+timedelta(hours=n)) for n in range(-23,49)]
        r=[{"hourly":{"time":t.copy(),**{k:[10]*72 for k in a.PARAM.values()}}} for x in w]
        for x in r[:bad]:
            x["hourly"]["ozone"][:7]=[None]*7
        return r

    def runqa(self,n):
        return a.jalankan(self.base,self.t,lambda w:self.api(w,n),self.t)

    def test_geometri(self):
        fs=json.loads((self.base/"referensi/batas_berau.geojson").read_text(encoding="utf8"))["features"]
        self.assertTrue(a.referensi(self.w))
        self.assertEqual(len(fs),110)
        self.assertEqual({x["kode"] for x in self.w},{f["properties"]["kode"] for f in fs})
        for f in fs:
            self.assertTrue(f["geometry"]["coordinates"])
            for pol in f["geometry"]["coordinates"]:
                for ring in pol:
                    self.assertTrue(len(ring)>=4 and ring[0]==ring[-1])

    def test_ambang_dan_riwayat(self):
        self.assertTrue(self.runqa(27))
        p=self.base/"terkini/web.json"
        awal=p.read_bytes()
        self.assertFalse(self.runqa(28))
        self.assertEqual(awal,p.read_bytes())
        self.assertTrue(self.runqa(0))
        self.assertEqual(len(a.baca_csv(self.base/"riwayat/2026-01-01.csv")),124)
        self.assertEqual(len(a.baca_csv(self.base/"per_jam/2026-01-01.csv")),110)
        log=a.baca_csv(self.base/"mutu/log_qa.csv")
        self.assertEqual(len(log),3)
        laporan=le.susun("2026-01",log,[],self.t+timedelta(hours=2))
        self.assertIn("1/2 (50.00%)",laporan)

    def test_gagal(self):
        def gagal(w):
            raise TimeoutError()
        self.assertFalse(a.jalankan(self.base,self.t,gagal,self.t))
        self.assertFalse((self.base/"terkini/web.json").exists())
        self.assertEqual(a.baca_csv(self.base/"mutu/log_qa.csv")[0]["status"],"GAGAL")

    def test_jam_valid_dan_duplikat(self):
        r=self.api(self.w)
        h=r[0]["hourly"]
        h["ozone"][:6]=[None,-1,float("nan"),float("inf"),None,None]
        r[1]["hourly"]["time"][1]=h["time"][0]
        d,k,b,f,q=a.proses(self.w,r,self.t)
        self.assertEqual(d[0]["o3_24j"],10)
        self.assertEqual(d[1]["ispu"],"")
        self.assertEqual(q["duplikasi_jam"],1)
        self.assertEqual(f[-1]["waktu_wita"],"2026-01-03T00:00")

    def test_batas_kategori(self):
        self.assertEqual([ispu.kategori(x)[0] for x in (0,51,101,201,301)], [x[1] for x in ispu.KATEGORI])
        self.assertEqual(ispu.sub_indeks("co",50000),500)

    def test_kalibrasi(self):
        data=[(i,2*i+1) for i in range(30)]
        self.assertNotIn("a",ml.evaluasi(data[:-1]))
        self.assertLess(ml.evaluasi(data)["mae_koreksi"],1e-8)
        self.assertNotIn("a",ml.evaluasi([(1,1)]*30))
        row=dict(tanggal="2026-01-01",jam_mulai_wita="00:00",kode_wilayah=self.w[0]["kode"],lokasi="A",satuan="ug/m3",pm2_5_alat="1",pm2_5_model="2")
        self.assertEqual(ml.pasangan([row,row]),[])
        self.assertIn("MAE 1.00",le.susun("2026-01",[],[row],self.t+timedelta(hours=1)))

