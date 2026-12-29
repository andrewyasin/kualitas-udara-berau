# SOP Pemanfaatan Big Data Kualitas Udara (DRAF - belum disahkan)
Unit: Bidang Persandian dan Statistik, Diskominfo Kabupaten Berau
Nomor: ................  Tanggal berlaku: ................  Disahkan oleh: ................

## 1. Tujuan
Menyediakan data statistik pendukung kualitas udara yang rutin, terdokumentasi, dan terjamin mutunya.
## 2. Ruang lingkup
Pengambilan, pengolahan, pemeriksaan mutu, penyebarluasan, dan evaluasi data kualitas udara 110 kampung/kelurahan.
## 3. Dasar
- Perpres 39/2019 tentang Satu Data Indonesia
- Perbup Berau 4/2022 tentang Penyelenggaraan Satu Data Indonesia Kabupaten Berau
- Permen LHK P.14/MENLHK/SETJEN/KUM.1/7/2020 tentang ISPU
## 4. Peran
| Peran | Tugas |
|---|---|
| Walidata (Diskominfo) | Mengelola pipeline, portal, dan evaluasi |
| Produsen data acuan (DLHK) | Memberikan hasil pengukuran lapangan |
| Pranata komputer / statistisi | Memantau, menangani gangguan, menyusun laporan |
| Kepala Bidang | Memeriksa dan mengesahkan laporan |
## 5. Prosedur
| No | Kegiatan | Pelaksana | Waktu | Keluaran |
|---|---|---|---|---|
| 1 | Tarik data API per titik wilayah | Sistem | Tiap jam | Data mentah |
| 2 | Rata-rata 24 jam (minimal 18 jam valid) | Sistem | Tiap jam | Konsentrasi |
| 3 | Hitung ISPU dan kategori | Sistem | Tiap jam | ISPU |
| 4 | Uji mutu; tolak bila kelengkapan < 75% | Sistem | Tiap jam | log_qa.csv |
| 5 | Terbitkan ke GitHub dan dashboard, sinkronkan Google Sheets | Sistem | Tiap jam | Data terbit |
| 6 | Periksa status pembaruan | Petugas | Tiap hari kerja | Catatan gangguan |
| 7 | Cocokkan dengan pengukuran DLHK | Petugas + DLHK | Tiap ada pengukuran | pengukuran_dlhk.csv |
| 8 | Susun laporan evaluasi | Petugas | Bulanan, paling lambat tanggal 10 | docs/evaluasi/ |
| 9 | Periksa, sahkan, tindak lanjuti | Kepala Bidang | Bulanan | Laporan bertanda tangan |
## 6. Penanganan gangguan
- API gagal: sistem mencoba 3 kali; data terakhir dipertahankan dan dashboard memberi peringatan setelah 3 jam.
- Kategori Tidak Sehat atau lebih: petugas konfirmasi ke DLHK sebelum membuat siaran resmi.
## 7. Keamanan
Portal Satu Data Berau hanya untuk pemeriksaan baca. Tidak ada pembaruan CKAN dari workflow. Batasi akses penyuntingan laporan dan spreadsheet kepada pengelola.
