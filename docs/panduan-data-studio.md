# Google Sheets → Data Studio

## Konfigurasi laporan Berau

- Rincian Wilayah menggunakan kampung_kelurahan. Filter Kecamatan dan Kampung / Kelurahan mengendalikan tabel 110 wilayah. Metrik MAX(ispu) diurutkan menurun. Waktu data berasal dari waktu_wita, bukan waktu cache.
- Peta dan Prakiraan menyematkan https://andrewyasin.github.io/kualitas-udara-berau/dashboard/ melalui URL Embed. Data diambil langsung dari GitHub sehingga jamnya bisa berbeda dari Sheets. Google dapat menampilkan pemberitahuan konten eksternal. Indeks kabupaten dihitung dari konsentrasi, bukan maksimum ISPU kampung.
- Laporan menggunakan kredensial pembaca. Untuk membaca tabel diperlukan akses laporan dan spreadsheet. Portal Satu Data Berau hanya untuk dibaca.

## Panduan replikasi dan opsi pengembangan

1. Buat spreadsheet khusus, atur zona waktu GMT+08 Makassar dan gunakan akun pengelola instansi. Buka Ekstensi → Apps Script, tempel seluruh apps_script/Kode.gs. Periksa alamat repositori pada BASE. Buka empat URL CSV untuk memastikan telah tersedia.
2. Jalankan pasang sekali dan tinjau izin. Skrip menjalankan sinkronisasi awal, kemudian membuat pemicu setiap jam milik akun pemasang. Hindari pemasangan dari beberapa akun. Gunakan sinkron untuk uji ulang. Lihat menu Eksekusi bila gagal. Hapus pemicu sinkron bila ingin berhenti.
3. Cocokkan jumlah baris tanpa judul, yakni kabupaten 1, kecamatan 13, kampung_kelurahan 110, prakiraan 496. Keempat berkas diperiksa sebelum ditulis. Jika jam berbeda akibat cache, ulangi nanti. Penulisan Google Sheets berlangsung per tab, sehingga gangguan saat penulisan perlu pemeriksaan ulang.
4. Di Data Studio buat laporan, pilih konektor Google Sheets, tambahkan satu sumber per tab dengan baris pertama sebagai nama kolom. Atur kode dan kode_kecamatan sebagai teks, waktu_wita dan jam_asal sebagai tanggal dan waktu, lokasi_peta sebagai Geo Latitude, Longitude, ispu dan semua kolom berakhiran _24j sebagai numerik. Hindari SUM untuk indeks.
5. Halaman Ringkasan memakai kabupaten untuk kartu MAX(ispu), kategori, parameter_kritis, waktu_wita, cakupan dan saran. Bandingkan 13 kecamatan dalam tabel terurut turun. Jangan memakai rata-rata indeks kampung untuk kartu kabupaten.
6. Halaman Wilayah memakai kampung_kelurahan. Tambahkan kontrol kecamatan dan nama, peta titik lokasi_peta, tabel nama, ispu, kategori, parameter_kritis serta PM2.5. Gunakan tautan dashboard web untuk poligon. Pembaca dapat melihat titik yang memiliki estimasi identik.
7. Halaman Prakiraan memakai satu kode terpilih, default 64.03. Buat grafik garis dengan waktu_wita, MAX(ispu), dan dimensi jam_ke_depan. Tampilkan jam_asal. Jangan gabungkan horizon dengan data terkini. Riwayat harian tersedia terpisah di GitHub.
8. Terapkan warna sesuai legenda dashboard. Tampilkan di setiap halaman teks “Estimasi CAMS sekitar 45 km melalui Open-Meteo (CC BY 4.0), tanpa HC. Bukan pengukuran lokal. Asap karhutla bisa luput. Acuan darurat DLHK Berau.” Sertakan jam data WITA dan tautan sumber. Periksa kembali setelah tiga jam jika laporan tertinggal.
9. Periksa hak akses laporan dan sumber Sheets dengan akun yang berwenang. Jangan sertakan rahasia dalam sumber.
10. Lakukan uji anonim desktop dan ponsel. Cocokkan jam, kategori dan nilai satu wilayah di CSV, Sheets, laporan serta dashboard web. Catat jeda tiap tahap. Pemicu per jam, cache dan penyegaran konektor dapat menyebabkan perbedaan waktu.

