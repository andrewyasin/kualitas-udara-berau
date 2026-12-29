"""ISPU sesuai Permen LHK No. P.14/2020 (konsentrasi rata-rata 24 jam, ug/m3)."""
INDEKS = [0, 50, 100, 200, 300, 500]
BATAS = {
    "pm10": [0, 50, 150, 350, 420, 500],
    "pm2_5": [0, 15.5, 55.4, 150.4, 250.4, 500],
    "so2": [0, 52, 180, 400, 800, 1200],
    "co": [0, 4000, 8000, 15000, 30000, 45000],
    "o3": [0, 120, 235, 400, 800, 1000],
    "no2": [0, 80, 200, 1130, 2260, 3000],
}
NAMA = {"pm10": "PM10", "pm2_5": "PM2.5", "so2": "SO2", "co": "CO", "o3": "O3", "no2": "NO2"}
KATEGORI = [  # batas atas, nama, warna kategori, saran untuk warga
    (50, "Baik", "#1B9E4B", "Aktivitas luar ruang dapat dilanjutkan bila kondisi setempat mendukung."),
    (100, "Sedang", "#1F6FD1", "Kelompok sensitif (anak, lansia, ibu hamil, penderita asma) kurangi aktivitas berat di luar."),
    (200, "Tidak Sehat", "#F2C200", "Kurangi aktivitas di luar. Pakai masker bila keluar rumah."),
    (300, "Sangat Tidak Sehat", "#D7261E", "Hindari aktivitas di luar. Tutup ventilasi saat asap pekat."),
    (10**9, "Berbahaya", "#111111", "Tetap di dalam ruangan. Segera ke fasilitas kesehatan bila sesak."),
]

def sub_indeks(parameter, x):
    batas = BATAS[parameter]
    if x >= batas[-1]:
        return 500
    for i in range(1, len(batas)):
        if x <= batas[i]:
            return (INDEKS[i] - INDEKS[i-1]) / (batas[i] - batas[i-1]) * (x - batas[i-1]) + INDEKS[i-1]

def kategori(nilai):
    for atas, nama, warna, saran in KATEGORI:
        if nilai <= atas:
            return nama, warna, saran

def hitung(konsentrasi):
    """konsentrasi: {parameter: rata-rata 24 jam}. ISPU = sub-indeks tertinggi."""
    sub = {p: sub_indeks(p, x) for p, x in konsentrasi.items() if x is not None and x >= 0}
    if not sub:
        return None
    kritis = max(sub, key=sub.get)
    nilai = int(sub[kritis] + 0.5)
    nama, warna, saran = kategori(nilai)
    return dict(ispu=nilai, kategori=nama, warna=warna, parameter_kritis=NAMA[kritis], saran=saran)
