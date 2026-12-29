# Kualitas Udara Kabupaten Berau

Pratinjau layanan informasi publik Diskominfo. **Estimasi CAMS global sekitar 45 km, bukan ISPU resmi atau pengukuran desa.** Asap karhutla lokal dapat luput. Untuk keadaan darurat utamakan pengukuran dan arahan DLHK Berau. HC tidak tersedia. Belum ada sensor waktu nyata yang terhubung.

## Struktur dan asumsi

| Lokasi | Isi |
|---|---|
| src/ | Python 3.12, pustaka standar. Pengumpulan, indeks, evaluasi, kalibrasi, CKAN dan pratinjau |
| data/referensi/ | 100 kampung, 10 kelurahan, 13 kecamatan, batas sederhana dan lisensi MIT |
| data/terkini/ | Empat CSV dan web.json sesudah pengambilan lolos |
| data/per_jam/ | Nilai model sesaat pada setiap jam yang lolos untuk validasi |
| data/riwayat/ | Berkas per tanggal WITA dengan satu baris per kode per jam yang lolos |
| data/mutu/ | log_qa.csv per percobaan, termasuk kegagalan yang tertangkap |
| data/validasi/ | Templat pasangan DLHK, simpan isian pada komputer terbatas |
| dashboard/ dan assets/logo/ | Peta SVG interaktif dan tempat logo resmi |
| .github/workflows/ | Jadwal menit ke-17 setiap jam dan pemicu manual |
| apps_script/ dan docs/ | Impor Sheets, panduan Data Studio, SOP draf, metode, evaluasi dan bukti |
| tests/ | Uji tanpa jaringan memakai SIMULASI |

Asumsi pemasangan ialah repositori publik GitHub khusus proyek, cabang main, akses tulis Actions, pemanfaatan nonkomersial dan waktu Asia/Makassar. [Buka dashboard](https://andrewyasin.github.io/kualitas-udara-berau/dashboard/) · [Cek pembaruan](https://github.com/andrewyasin/kualitas-udara-berau/actions). Sumber weather.com tidak diambil.

## Coba di komputer

Jalankan python src/pratinjau.py lalu buka **Pratinjau-SIMULASI.html** langsung di Chrome. Angka, prakiraan dan waktu dibuat untuk menguji tampilan. Mode ini tidak menulis CSV atau log. Untuk jalur operasional, buka terminal di folder yang berisi README ini.

~~~sh
python -m unittest discover -s tests -v
python src/ambil_data.py
python -m http.server 8000 --bind 127.0.0.1
~~~

Buka http://127.0.0.1:8000/dashboard/ setelah pengambilan berhasil. Hentikan server dengan Ctrl+C. Tanpa koneksi API, periksa log. Jalankan latihan pada salinan terpisah supaya log lokal tidak tercampur dengan evaluasi resmi. Untuk membuat ulang HTML contoh gunakan python src/pratinjau.py.

## Pasang dari awal

1. Ekstrak ZIP. Unggah **isi** folder proyek, termasuk .github, ke root repositori. Gunakan Git atau GitHub Desktop agar folder tersembunyi ikut terkirim. Jangan unggah pasangan alat, data pribadi atau kunci. Pertahankan CSV validasi kosong dengan kepala kolom.
2. Aktifkan Actions serta izin baca dan tulis untuk workflow. Pastikan aturan cabang mengizinkan commit bot. Jalankan **Actions → Udara Berau → Run workflow** pada main. Periksa log, kesesuaian waktu WITA, seluruh kategori dan empat CSV. Jadwal dapat tertunda atau terlewat. Jam data model dan jam penerbitan model berbeda.
3. Aktifkan Pages dari main, folder root. Buka https://andrewyasin.github.io/kualitas-udara-berau/dashboard/ . Pada alamat standar tersebut halaman membaca data dari raw.githubusercontent.com cabang main supaya tidak bergantung pada build Pages tiap jam. Domain khusus perlu mengatur base di dashboard/index.html. Penyegaran halaman tiap lima menit dapat terpengaruh cache. Gunakan assets/logo/README.md untuk dua logo resmi.
4. Hubungkan [Sheets dan Data Studio](docs/panduan-data-studio.md). Di CKAN buat dataset dengan penjelasan resolusi, keterbatasan dan atribusi. Tambahkan resource URL laporan yang telah disetujui untuk publik. Uji melalui jendela privat.
5. Opsional untuk CSV langsung, siapkan resource unggahan per tabel di CKAN dan catat ID resource, bukan ID dataset. Pada Settings → Secrets and variables → Actions masukkan CKAN_API_KEY milik akun yang berwenang serta ID terkait di CKAN_RES_KAMPUNG, CKAN_RES_KECAMATAN, CKAN_RES_KABUPATEN, CKAN_RES_PRAKIRAAN. Tanpa kunci skrip melewati CKAN. Gunakan resource uji lebih dahulu. Skrip memperbarui berkas melalui resource_patch hanya untuk ID terisi. Verifikasi setiap unduhan, waktu dan DataStore bila digunakan. Bila sebagian gagal, periksa semua resource sebelum menjalankan ulang.
6. Periksa laporan bulan lalu di docs/evaluasi. Pada basis kerja privat jalankan python src/laporan_evaluasi.py 2026-12 untuk menghitung ulang periode pilihan. Laporan otomatis di GitHub hanya memakai log dan templat kosong. Simpan versi dengan pengukuran serta pengesahan di arsip terbatas terpisah. Laporan akhir memerlukan pemeriksaan manusia.

## Pemeriksaan dan rujukan

- [Metode, mutu, 5V dan bukti](docs/metodologi-dan-epss.md) · [SOP](docs/SOP-pemanfaatan-big-data.md) · [Profil lulusan](docs/profil-lulusan-sains-data.md)
- [Open-Meteo Air Quality](https://open-meteo.com/en/docs/air-quality-api), Copernicus Atmosphere Monitoring Service (CAMS) global. Data diolah menjadi rerata, indeks, prakiraan dan agregat menurut [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Tinjau [syarat layanan gratis](https://open-meteo.com/en/terms) dan kuota sebelum produksi.
- [Nama dan kode](https://github.com/cahyadsn/wilayah) serta [batas](https://github.com/cahyadsn/wilayah_boundaries/blob/main/db/kel/64/wilayah_boundaries_kel_64.03.sql) © Cahya DSN, MIT. Poligon disederhanakan untuk visualisasi. Untuk membuat ulang, unduh db/wilayah.sql dan db/kel/64/wilayah_boundaries_kel_64.03.sql dari repositori masing-masing, jalankan python src/buat_wilayah.py wilayah.sql wilayah_boundaries_kel_64.03.sql lalu ulangi uji dan pembuatan pratinjau.
- Hasil uji lokal tercatat di [catatan pengujian](docs/pengujian.md).

