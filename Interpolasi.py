import time
import sys
import numpy as np
import pandas as pd

def muat_data(nama_file, nama_sheet="Data_Harian"):
    df = pd.read_excel(nama_file, sheet_name=nama_sheet)
    df["Hari_Ke"] = np.arange(1, len(df) + 1, dtype=float)
    return df

def koefisien_newton(x_data, y_data):
    n = len(x_data)
    tabel = np.zeros((n, n), dtype=float)
    tabel[:, 0] = y_data

    for j in range(1, n):
        for i in range(n - j):
            tabel[i, j] = (tabel[i + 1, j - 1] - tabel[i, j - 1]) / (x_data[i + j] - x_data[i])

    return tabel[0, :], tabel

def evaluasi_newton(x_data, koef, x_target):
    n = len(koef)
    hasil = koef[0]
    faktor = 1.0
    for i in range(1, n):
        faktor *= (x_target - x_data[i - 1])
        hasil += koef[i] * faktor
    return hasil

def interpolasi_lagrange(x_data, y_data, x_target):
    n = len(x_data)
    hasil = 0.0
    for i in range(n):
        basis = 1.0
        for j in range(n):
            if i != j:
                basis *= (x_target - x_data[j]) / (x_data[i] - x_data[j])
        hasil += y_data[i] * basis
    return hasil

def interpolasi_linear(x_data, y_data, x_target):
    idx_kiri = np.where(x_data < x_target)[0][-1]
    idx_kanan = np.where(x_data > x_target)[0][0]
    x0, y0 = x_data[idx_kiri], y_data[idx_kiri]
    x1, y1 = x_data[idx_kanan], y_data[idx_kanan]
    return y0 + ((y1 - y0) / (x1 - x0)) * (x_target - x0)

def uji_satu_kasus(df, hari_mulai_celah, panjang_celah, titik_kiri, titik_kanan):
    idx_mulai = hari_mulai_celah - 1
    
    if idx_mulai - titik_kiri < 0 or idx_mulai + panjang_celah + titik_kanan > len(df):
        print("\nError: Titik/simpul sampel melebihi batas dataset (sebelum 1 Jan atau sesudah 31 Des).")
        return

    idx_sampel = list(range(idx_mulai - titik_kiri, idx_mulai)) + list(range(idx_mulai + panjang_celah, idx_mulai + panjang_celah + titik_kanan))
    idx_target = list(range(idx_mulai, idx_mulai + panjang_celah))

    xs = df["Hari_Ke"].iloc[idx_sampel].values
    ys = df["T2M (°C)"].iloc[idx_sampel].values

    koef, tabel_dd = koefisien_newton(xs, ys)

    print(f"\n=== HASIL UJI MANUAL CELAH {panjang_celah} HARI ===")
    print(f"Titik/Simpul x (Hari ke-) : {xs.astype(int)}")
    print(f"Nilai sampel y (T2M °C)   : {ys}")
    
    print("\nTabel Beda Terbagi Newton:")
    for baris in tabel_dd:
        # Konversi ke float biasa untuk menghilangkan teks "np.float64"
        print([round(float(val), 5) if val != 0 else 0.0 for val in baris])
    
    print("\n--- Evaluasi Harian ---")
    for idx in idx_target:
        xt = df["Hari_Ke"].iloc[idx]
        yt = df["T2M (°C)"].iloc[idx]
        tgl = pd.to_datetime(df["DATE"].iloc[idx]).strftime("%Y-%m-%d")
        
        n_eval = evaluasi_newton(xs, koef, xt)
        l_eval = interpolasi_lagrange(xs, ys, xt)
        lin_eval = interpolasi_linear(xs, ys, xt)
        
        print(f"\nTanggal {tgl} | Hari ke-{int(xt)} (Suhu Asli: {yt:.2f} °C)")
        print(f" > Newton   : P_n({int(xt)}) = {n_eval:.4f} °C (Galat: {abs(yt-n_eval):.4f} °C)")
        print(f" > Lagrange : P_n({int(xt)}) = {l_eval:.4f} °C (Galat: {abs(yt-l_eval):.4f} °C)")
        print(f" > Linear   : P_1({int(xt)}) = {lin_eval:.4f} °C (Galat: {abs(yt-lin_eval):.4f} °C)")
    print()

def simulasi_acak(df, daftar_celah, titik_kiri, titik_kanan, jumlah_percobaan):
    np.random.seed(42)
    x_all = df["Hari_Ke"].values
    y_all = df["T2M (°C)"].values
    n_data = len(df)

    print(f"\n=== SIMULASI {jumlah_percobaan} PERCOBAAN ACAK ({titik_kiri} Simpul Kiri, {titik_kanan} Simpul Kanan) ===")
    print(f"{'Celah':<8} {'MAE Newton':<15} {'MAE Lagrange':<15} {'MAE Linear':<15} {'Waktu Newton':<15} {'Waktu Lagrange':<15}")

    for celah in daftar_celah:
        batas_bawah = titik_kiri
        batas_atas = n_data - celah - titik_kanan
        
        # Mencegah error jika ukuran percobaan lebih besar dari data yang tersedia
        ukuran_sampel = min(jumlah_percobaan, batas_atas - batas_bawah + 1)
        
        posisi_acak = np.random.choice(range(batas_bawah, batas_atas + 1), size=ukuran_sampel, replace=False)

        galat_newton, galat_lagrange, galat_linear = [], [], []
        waktu_newton, waktu_lagrange = 0.0, 0.0

        for idx_mulai in posisi_acak:
            idx_sampel = list(range(idx_mulai - titik_kiri, idx_mulai)) + list(range(idx_mulai + celah, idx_mulai + celah + titik_kanan))
            idx_target = list(range(idx_mulai, idx_mulai + celah))

            xs = x_all[idx_sampel]
            ys = y_all[idx_sampel]
            xt_list = x_all[idx_target]
            yt_list = y_all[idx_target]

            t0 = time.perf_counter()
            koef, _ = koefisien_newton(xs, ys)
            pred_n = [evaluasi_newton(xs, koef, xt) for xt in xt_list]
            waktu_newton += (time.perf_counter() - t0)

            t0 = time.perf_counter()
            pred_l = [interpolasi_lagrange(xs, ys, xt) for xt in xt_list]
            waktu_lagrange += (time.perf_counter() - t0)

            pred_lin = [interpolasi_linear(xs, ys, xt) for xt in xt_list]

            galat_newton.extend(np.abs(yt_list - pred_n))
            galat_lagrange.extend(np.abs(yt_list - pred_l))
            galat_linear.extend(np.abs(yt_list - pred_lin))

        print(
            f"{celah:<8} "
            f"{np.mean(galat_newton):<15.2f} "
            f"{np.mean(galat_lagrange):<15.2f} "
            f"{np.mean(galat_linear):<15.2f} "
            f"{waktu_newton * 1000:<15.2f} "
            f"{waktu_lagrange * 1000:<15.2f}"
        )
    print()

if __name__ == "__main__":
    print("=== PROGRAM INTERPOLASI SUHU UDARA (T2M) ===")
    try:
        data_suhu = muat_data("T2M 2025.xlsx", "Data_Harian")
        print("Dataset berhasil dimuat (365 hari).")
    except FileNotFoundError:
        print("Error: File 'T2M 2025.xlsx' tidak ditemukan di folder yang sama.")
        sys.exit()

    while True:
        print("===============================================")
        print("PILIHAN MENU:")
        print("1. Uji Satu Kasus (Untuk pembuktian manual)")
        print("2. Simulasi Acak (Untuk tabel rekapitulasi)")
        print("3. Keluar Program")
        print("===============================================")
        
        pilihan = input("Pilih menu (1/2/3): ")
        
        if pilihan == '1':
            print("\n--- MENU 1: UJI SATU KASUS ---")
            try:
                input_hari = int(input("Masukkan hari mulai celah (contoh: 45)    : "))
                input_celah = int(input("Masukkan panjang celah (contoh: 2)        : "))
                input_kiri = int(input("Masukkan jumlah simpul di KIRI (contoh: 2)  : "))
                input_kanan = int(input("Masukkan jumlah simpul di KANAN (contoh: 2) : "))
                uji_satu_kasus(data_suhu, input_hari, input_celah, input_kiri, input_kanan)
            except ValueError:
                print("Error: Input harus berupa angka bulat.")
        
        elif pilihan == '2':
            print("\n--- MENU 2: SIMULASI PERCOBAAN ACAK ---")
            try:
                input_percobaan_str = input("Masukkan jumlah percobaan (tekan Enter untuk default 200) : ")
                input_percobaan = int(input_percobaan_str) if input_percobaan_str.strip() else 200
                
                input_kiri = int(input("Masukkan jumlah simpul KIRI (contoh: 2)                     : "))
                input_kanan = int(input("Masukkan jumlah simpul KANAN (contoh: 2)                    : "))
                
                input_celah_str = input("Masukkan daftar celah dipisah koma (tekan Enter untuk 1,2,3,5,7,14): ")
                if input_celah_str.strip():
                    daftar_celah_uji = [int(x.strip()) for x in input_celah_str.split(',')]
                else:
                    daftar_celah_uji = [1, 2, 3, 5, 7, 14]
                    
                simulasi_acak(data_suhu, daftar_celah_uji, titik_kiri=input_kiri, titik_kanan=input_kanan, jumlah_percobaan=input_percobaan)
            except ValueError:
                print("Error: Input tidak valid. Pastikan format angka benar.")
                
        elif pilihan == '3':
            print("\nKeluar dari program. Terima kasih!")
            break
            
        else:
            print("\nPilihan tidak valid. Silakan ketik angka 1, 2, atau 3.")