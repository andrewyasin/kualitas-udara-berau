import sys, unittest
from datetime import datetime, timedelta
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import ispu, ambil_data as a, laporan_evaluasi as le

class Uji(unittest.TestCase):
    def test_titik_batas(self):
        for p, batas in ispu.BATAS.items():
            for x, i in zip(batas, ispu.INDEKS):
                self.assertAlmostEqual(ispu.sub_indeks(p, x), i, msg=p)
    def test_interpolasi_dan_kritis(self):
        h = ispu.hitung({"pm2_5": 35.45, "pm10": 50})
        self.assertEqual((h["ispu"], h["parameter_kritis"], h["kategori"]), (75, "PM2.5", "Sedang"))
        self.assertIsNone(ispu.hitung({"pm2_5": None}))
    def test_alur_penuh(self):
        w = a.baca_csv(a.ROOT / "data/referensi/wilayah_berau.csv")
        self.assertEqual((len(w), len({x["kode_kecamatan"] for x in w})), (110, 13))
        awal = datetime(2027, 1, 1)
        waktu = [(awal + timedelta(hours=i)).strftime("%Y-%m-%dT%H:00") for i in range(120)]
        r = [{"latitude": 2.0, "longitude": 117.2, "hourly": {"time": waktu, **{k: [10.0]*120 for k in a.PARAM.values()}}} for _ in w]
        desa, kec, kab, prak, mutu = a.proses(w, r, datetime(2027, 1, 3, 12))
        self.assertEqual((len(desa), len(kec), len(prak), mutu["kelengkapan_persen"]), (110, 13, 496, 100.0))
        self.assertEqual(kab["ispu"], 32)
    def test_laporan_jujur_tanpa_data(self):
        self.assertIn("Belum ada data", le.susun("2027-01", [], []))

if __name__ == "__main__":
    unittest.main()
