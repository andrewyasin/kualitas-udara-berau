# Metode dan bukti pemanfaatan big data

## Batas interpretasi

CAMS global beresolusi sekitar 45 km. Titik wilayah yang berdekatan bisa mewakili sel yang sama. Angka per kampung merupakan estimasi, bukan hasil alat ukur. Asap karhutla lokal bisa luput. Ikuti pengukuran DLHK Berau untuk keadaan darurat. Tidak ada sensor waktu nyata yang terhubung. Tanpa HC, indeks enam polutan dapat lebih rendah dari hasil yang mencakup semua parameter.

Dasar daerah [Perbup Berau 4/2022](https://jdih.beraukab.go.id/dokumen/view?id=11). Acuan teknis [Permen LHK P.14/2020, Lampiran I halaman 10–11 dan Lampiran II halaman 14–15](https://ppkl.menlhk.go.id/website/filebox/988/210704011643PERMEN%20ISPU%20NO%2014%20TAHUN%202020.pdf). Penerapan pada model, bobot wilayah, pembatasan skor dan ambang kelengkapan wilayah merupakan keputusan teknis proyek. Hasil ini tidak menggantikan penetapan resmi berbasis stasiun pemantauan.

## Perhitungan yang dapat diulang

Ambil jam t WITA dan 23 jam sebelumnya. Pilih nilai numerik berhingga ≥0 pada waktu yang sesuai. Per parameter perlu minimal 18 dari 24 nilai. Seri dengan duplikasi jam atau tanpa penanda waktu t ditolak per lokasi. Satuan µg/m³. Hitung rata-rata aritmetika tanpa imputasi, kemudian interpolasikan sebelum pembulatan.

|Parameter|0|50|100|200|300|500*|
|---|---:|---:|---:|---:|---:|---:|
|PM10|0|50|150|350|420|500|
|PM2.5|0|15,5|55,4|150,4|250,4|500|
|SO₂|0|52|180|400|800|1200|
|CO|0|4000|8000|15000|30000|45000|
|O₃|0|120|235|400|800|1000|
|NO₂|0|80|200|1130|2260|3000|

*Lampiran menyebut baris terakhir >300. Proyek memakai titik atas 500 sesuai spesifikasi dan membatasi skor di sana. Untuk X di antara Xb dan Xa, hitung I = Ib + (Ia − Ib) × (X − Xb) / (Xa − Xb). Gunakan subindeks terbesar. Pembulatan setengah ke atas ke bilangan bulat, nilai seri mengikuti urutan pm2_5, pm10, co, no2, so2, o3. CSV konsentrasi dibulatkan dua desimal.

|ISPU|Kategori|Pesan ringkas|
|---|---|---|
|0–50|Hijau • Baik|Beraktivitas sesuai kondisi sekitar.|
|51–100|Biru • Sedang|Kelompok sensitif mengurangi kegiatan berat di luar.|
|101–200|Kuning • Tidak Sehat|Kurangi kegiatan di luar dan pakai masker bila keluar.|
|201–300|Merah • Sangat Tidak Sehat|Hindari kegiatan luar dan paparan asap.|
|>300|Hitam • Berbahaya|Bertahan di ruang berudara bersih dan segera cari bantuan bila sesak.|

Satu desa valid bila semua parameter lolos. Hitung ulang indeks dari rata-rata konsentrasi desa valid dengan bobot sama, langsung dari desa ke tiap tingkat. Jangan menjumlahkan indeks. Agregat kosong bila cakupan setempat di bawah 75%. ispu_tertinggi menunjukkan maksimum desa valid yang dapat berbeda dari indeks agregat. Bobot ini tidak memperhitungkan penduduk atau luas. Sel grid berulang dapat terwakili berkali-kali.

Publikasi terkini mensyaratkan ≥83 wilayah dan ≥11.880 dari 15.840 nilai jam-parameter-wilayah. Prakiraan +6, +12, +24 dan +48 memakai jendela 24 jam yang berakhir di waktu target, termasuk sebagian waktu sebelumnya untuk horizon pendek. Nilai prakiraan yang tidak lolos dibiarkan kosong. Kualitas prakiraan belum diuji. Jadwal pengambilan per jam tidak menunjukkan pembaruan model atau pengukuran fisik per jam.

## Validasi DLHK

Gunakan templat data/validasi/pengukuran_dlhk.csv secara lokal. Satu baris per kode, stasiun tetap dan jam awal WITA, tanggal YYYY-MM-DD, jam HH:00, lokasi berupa ID stasiun stabil. Masukkan alat yang telah diperiksa dan model mentah pada jam dan posisi sebanding, satuan ug/m3 atau µg/m³. Gunakan nilai per jam dari arsip masukan Open-Meteo yang dicatat saat pengambilan atau ekspor sejajar yang disetujui DLHK. Jangan pasangkan pengukuran sesaat dengan kolom _24j. Ambil pm2_5 dari data/per_jam/YYYY-MM-DD.csv untuk kode dan jam yang sama. Ini nilai model pada jam tersebut, bukan rerata 24 jam. Verifikasi kesetaraan waktu integrasi dan koordinat alat dengan DLHK. Arsip hanya mencakup jam yang lolos. Jangan menyebarkan identitas petugas.

Laporan mengukur PM2.5 dengan MAE, RMSE dan bias bertanda dari pasangan sah dalam bulan. Pasangan duplikat dikeluarkan seluruhnya. Jalankan python src/kalibrasi.py untuk regresi linier per lokasi pada seluruh riwayat lokal. Minimal 30 pasangan berurutan menurut waktu. Latih awal pada separuh pertama dan uji pada tiga blok berikut dengan pelatihan yang makin panjang, tanpa mengacak waktu. Prediksi dibatasi minimal nol. Bandingkan MAE koreksi dengan MAE mentah pada sampel uji yang sama. Variasi prediktor harus memadai, kemiringan positif dan MAE membaik sebelum menjadi kandidat. Koefisien akhir dihitung ulang pada semua pasangan. Telaah musim, sebaran asap dan data uji baru bersama DLHK sebelum pemakaian. Koreksi tidak diterapkan ke produk publik.

## 5V

|Aspek|Penerapan dan batas bukti|
|---|---|
|Volume|110 × 6 × 24 = 15.840 nilai kandidat per jendela. Jendela bertumpang tindih. Ini kapasitas desain, bukan volume yang sudah terkumpul.|
|Velocity|Penarikan terjadwal per jam. Periksa lag dan jam hilang di laporan.|
|Variety|JSON model, CSV kode dan histori, GeoJSON, serta templat pengukuran lokal.|
|Veracity|Validasi satuan, cakupan, duplikasi dan kewajaran PM2.5 terhadap PM10. Periksa akurasi setelah alat tersedia.|
|Value|Peta, perbandingan, prakiraan dan panduan warga. Ukur pemanfaatan melalui catatan keputusan serta umpan balik.|

## Pemetaan bukti EPSS • 0303 sesuai permintaan

|Kebutuhan|Artefak yang tersedia|Bukti yang masih diperlukan|
|---|---|---|
|Prosedur standar|SOP-pemanfaatan-big-data.md|Nomor, penetapan, pengesahan dan sosialisasi|
|Pelaksanaan|Kode, workflow, pengujian SIMULASI|Riwayat Actions nyata, versi data, tangkapan portal dan catatan pemanfaatan|
|Evaluasi dan penjaminan mutu|Generator laporan, pengujian ambang dan register|Log produksi satu periode, telaah dan laporan disahkan|
|Akurasi dan sensor|Templat dan kode validasi silang|Alat, metadata, pasangan sah, hasil verifikasi DLHK|
|Tindak lanjut|Format register|Bukti penyelesaian, pengujian ulang dan perubahan SOP|

Pastikan kode indikator dengan instrumen BPS tahun penilaian. Pemanfaatan keluaran model global tidak membuktikan pemrosesan data sensor lokal atau kelulusan indikator secara otomatis.

