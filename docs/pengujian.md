# Catatan pengujian lokal

- Python 3.12, 10 uji unittest lulus dengan SIMULASI. Mencakup batas konsentrasi, interpolasi, kategori, cakupan, waktu, geometri, pencegahan penimpaan saat kurang lengkap, histori unik, kegagalan jaringan tiruan, laporan dan kalibrasi.
- Seluruh nama dan kode 110 wilayah serta 13 kecamatan cocok dengan db/wilayah.sql. Semua titik cocok dengan SQL batas pada lima desimal. Poligon kecil Balikukup dipulihkan dari sumber. Belum ada audit topologi atau persetujuan batas oleh instansi.
- Chrome lokal, 110 area, 13 baris kecamatan, pilihan Balikukup, empat horizon, reset, lebar 375 piksel dan peringatan lebih dari tiga jam diuji menggunakan SIMULASI. Apps Script lolos pemeriksaan sintaks JavaScript saja.
- Akses API langsung gagal pada resolusi DNS. GitHub Actions, Google Sheets, Data Studio, CKAN, sensor dan akurasi lapangan belum diuji dengan layanan nyata. Tidak ada angka operasional dalam paket.

