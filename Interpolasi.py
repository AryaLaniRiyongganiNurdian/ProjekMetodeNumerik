# Mengimpor modul time untuk mengukur lama proses perhitungan.
import time

# Mengimpor modul sys untuk menghentikan program jika file data tidak ditemukan.
import sys

# Mengimpor NumPy dengan nama np untuk operasi numerik dan pengolahan array.
import numpy as np

# Mengimpor pandas dengan nama pd untuk membaca dan mengolah data berbentuk tabel.
import pandas as pd

# Mendefinisikan fungsi untuk memuat data dari file Excel.
# nama_file adalah nama atau lokasi file Excel, dan nama_sheet adalah nama lembar yang dibaca.
# Jika nama_sheet tidak diberikan, fungsi membaca lembar "Data_Harian".
def muat_data(nama_file, nama_sheet="Data_Harian"):
    # Membaca lembar Excel yang dipilih dan menyimpannya sebagai DataFrame.
    df = pd.read_excel(nama_file, sheet_name=nama_sheet)
    # Menambahkan kolom Hari_Ke berisi nomor hari dari 1 sampai jumlah baris data.
    # Batas akhir np.arange tidak ikut diambil, sehingga batasnya ditulis len(df) + 1.
    # dtype=float menyimpan nomor hari sebagai bilangan titik mengambang.
    df["Hari_Ke"] = np.arange(1, len(df) + 1, dtype=float)
    # Mengembalikan DataFrame yang sudah memiliki kolom Hari_Ke.
    return df

# Membentuk tabel beda terbagi Newton dari x_data (hari sampel) dan y_data (suhu sampel).
def koefisien_newton(x_data, y_data):
    # Menghitung jumlah simpul sampel dari banyaknya nilai x dalam x_data.
    n = len(x_data)
    # Menyiapkan tabel n × n berisi nol bertipe float untuk menyimpan beda terbagi.
    tabel = np.zeros((n, n), dtype=float)
    # Mengisi kolom pertama dengan suhu sampel sebagai beda terbagi orde nol.
    tabel[:, 0] = y_data

    # Mengisi kolom orde 1 sampai n - 1 secara berurutan.
    for j in range(1, n):
        # Mengisi n - j baris yang dapat dihitung pada orde j.
        # Setiap beda terbagi orde j memerlukan j + 1 simpul berturut-turut.
        for i in range(n - j):
            # Mengurangkan dua beda terbagi orde j - 1 dari baris yang bersebelahan.
            # Hasilnya dibagi dengan selisih nilai x pada kedua ujung kelompok simpul, yaitu x[i + j] - x[i].
            tabel[i, j] = (tabel[i + 1, j - 1] - tabel[i, j - 1]) / (x_data[i + j] - x_data[i])

    # Mengembalikan baris pertama sebagai koefisien Newton dan tabel lengkap untuk ditampilkan.
    return tabel[0, :], tabel

# Menghitung nilai polinomial Newton pada hari x_target dengan koefisien yang sudah dihitung.
def evaluasi_newton(x_data, koef, x_target):
    # Mengambil jumlah koefisien, yaitu banyaknya suku pada polinomial Newton.
    n = len(koef)
    # Memulai hasil dari koefisien pertama, yaitu suku konstanta polinomial.
    hasil = koef[0]
    # Memulai hasil kali faktor dari 1 agar faktor pertama dapat langsung dikalikan.
    faktor = 1.0
    # Menelusuri koefisien orde 1 sampai n - 1 setelah suku konstanta dimasukkan.
    for i in range(1, n):
        # Mengalikan hasil kali sebelumnya dengan faktor baru (x_target - x_data[i - 1]).
        # Pada iterasi ke-i, faktor memuat hasil kali dari simpul pertama hingga simpul berindeks i - 1.
        faktor *= (x_target - x_data[i - 1])
        # Menambahkan suku ke-i, yaitu koefisien Newton dikali hasil kali faktor untuk orde tersebut.
        hasil += koef[i] * faktor
    # Mengembalikan perkiraan suhu pada hari target menurut metode Newton.
    return hasil

# Menghitung perkiraan suhu pada x_target dengan polinomial Lagrange dari seluruh simpul sampel.
def interpolasi_lagrange(x_data, y_data, x_target):
    # Menghitung jumlah simpul yang dipakai untuk membentuk basis Lagrange.
    n = len(x_data)
    # Memulai penjumlahan polinomial dari nol.
    hasil = 0.0
    # Memilih satu simpul i untuk menghitung basis Lagrange L_i(x_target).
    for i in range(n):
        # Memulai hasil kali untuk basis simpul i dari 1.
        basis = 1.0
        # Menelusuri indeks j untuk membentuk faktor dari simpul lain.
        for j in range(n):
            # Melewati simpul i sendiri agar penyebut x_data[i] - x_data[j] tidak bernilai nol saat i sama dengan j.
            if i != j:
                # Mengalikan basis dengan faktor untuk simpul j.
                # Pembilang adalah jarak bertanda dari hari target ke simpul j.
                # Penyebut adalah jarak bertanda dari simpul i ke simpul j.
                basis *= (x_target - x_data[j]) / (x_data[i] - x_data[j])
        # Menambahkan kontribusi simpul i, yaitu suhu sampel y_data[i] dikali nilai basisnya.
        hasil += y_data[i] * basis
    # Mengembalikan jumlah semua kontribusi sebagai perkiraan suhu menurut metode Lagrange.
    return hasil

# Menghitung perkiraan suhu dari dua simpul yang mengapit hari target.
# Sampel disusun menurut hari, dengan minimal satu simpul di setiap sisi target.
def interpolasi_linear(x_data, y_data, x_target):
    # Mengambil indeks terakhir yang harinya lebih kecil dari x_target, yaitu simpul terdekat di kiri.
    idx_kiri = np.where(x_data < x_target)[0][-1]
    # Mengambil indeks pertama yang harinya lebih besar dari x_target, yaitu simpul terdekat di kanan.
    idx_kanan = np.where(x_data > x_target)[0][0]
    # Mengambil pasangan hari x0 dan suhu y0 dari simpul kiri.
    x0, y0 = x_data[idx_kiri], y_data[idx_kiri]
    # Mengambil pasangan hari x1 dan suhu y1 dari simpul kanan.
    x1, y1 = x_data[idx_kanan], y_data[idx_kanan]
    # Menghitung kemiringan garis dengan (y1 - y0) / (x1 - x0).
    # Mengalikan kemiringan dengan jarak dari x0 ke hari target, lalu menambahkannya ke y0.
    return y0 + ((y1 - y0) / (x1 - x0)) * (x_target - x0)

# Menjalankan uji manual pada satu celah yang dimulai pada hari dan panjang yang dipilih.
# titik_kiri dan titik_kanan menentukan jumlah simpul sampel di setiap sisi celah.
def uji_satu_kasus(df, hari_mulai_celah, panjang_celah, titik_kiri, titik_kanan):
    # Mengubah nomor hari yang dimulai dari 1 menjadi indeks posisi baris yang dimulai dari 0.
    idx_mulai = hari_mulai_celah - 1
    
    # Memeriksa apakah simpul pertama berada sebelum baris awal atau batas akhir pengambilan melebihi jumlah baris.
    if idx_mulai - titik_kiri < 0 or idx_mulai + panjang_celah + titik_kanan > len(df):
        # Menampilkan pesan bahwa simpul yang diminta berada di luar batas data.
        print("\nError: Titik/simpul sampel melebihi batas dataset (sebelum 1 Jan atau sesudah 31 Des).")
        # Mengakhiri uji kasus ini dan mengembalikan kendali ke menu.
        return

    # Menggabungkan indeks simpul tepat sebelum celah dan tepat setelah celah.
    # Bagian kanan dimulai dari idx_mulai + panjang_celah, yaitu indeks pertama setelah celah.
    idx_sampel = list(range(idx_mulai - titik_kiri, idx_mulai)) + list(range(idx_mulai + panjang_celah, idx_mulai + panjang_celah + titik_kanan))
    # Membuat daftar indeks hari di dalam celah untuk diprediksi.
    idx_target = list(range(idx_mulai, idx_mulai + panjang_celah))

    # Mengambil nomor hari dari baris sampel sebagai array nilai x.
    xs = df["Hari_Ke"].iloc[idx_sampel].values
    # Mengambil suhu dari baris sampel yang sama sebagai array nilai y.
    ys = df["T2M (°C)"].iloc[idx_sampel].values

    # Menghitung koefisien dan tabel beda terbagi Newton sekali untuk semua hari target pada celah.
    koef, tabel_dd = koefisien_newton(xs, ys)

    # Menampilkan judul uji manual beserta panjang celah dalam satuan hari.
    print(f"\n=== HASIL UJI MANUAL CELAH {panjang_celah} HARI ===")
    # Menampilkan nomor hari simpul sebagai bilangan bulat agar lebih mudah dibaca.
    print(f"Titik/Simpul x (Hari ke-) : {xs.astype(int)}")
    # Menampilkan suhu asli dari semua simpul yang dipakai untuk interpolasi.
    print(f"Nilai sampel y (T2M °C)   : {ys}")
    
    # Menampilkan judul tabel beda terbagi Newton.
    print("\nTabel Beda Terbagi Newton:")
    # Membaca tabel beda terbagi satu baris per iterasi untuk ditampilkan.
    for baris in tabel_dd:
        # Konversi ke float biasa untuk menghilangkan teks "np.float64"
        # Membulatkan nilai yang tampil hingga lima angka di belakang koma dan menulis nilai nol sebagai 0.0.
        print([round(float(val), 5) if val != 0 else 0.0 for val in baris])
    
    # Menampilkan judul bagian evaluasi untuk masing-masing hari target.
    print("\n--- Evaluasi Harian ---")
    # Menelusuri setiap posisi baris di dalam celah yang sedang diuji.
    for idx in idx_target:
        # Mengambil nomor hari yang digunakan sebagai nilai x target.
        xt = df["Hari_Ke"].iloc[idx]
        # Mengambil suhu asli pada hari target untuk menghitung galat prediksi.
        yt = df["T2M (°C)"].iloc[idx]
        # Mengubah nilai kolom DATE menjadi tanggal dan memformatnya sebagai tahun-bulan-tanggal.
        tgl = pd.to_datetime(df["DATE"].iloc[idx]).strftime("%Y-%m-%d")
        
        # Mengevaluasi polinomial Newton pada hari target dengan koefisien yang sudah tersedia.
        n_eval = evaluasi_newton(xs, koef, xt)
        # Menghitung perkiraan suhu Lagrange pada hari target dari semua simpul sampel.
        l_eval = interpolasi_lagrange(xs, ys, xt)
        # Menghitung perkiraan suhu linear pada hari target dari dua simpul yang mengapitnya.
        lin_eval = interpolasi_linear(xs, ys, xt)
        
        # Menampilkan tanggal, nomor hari, dan suhu asli dengan dua angka di belakang koma.
        print(f"\nTanggal {tgl} | Hari ke-{int(xt)} (Suhu Asli: {yt:.2f} °C)")
        # Menampilkan prediksi Newton dan galat absolut abs(suhu asli - prediksi) dengan empat angka di belakang koma.
        print(f" > Newton   : P_n({int(xt)}) = {n_eval:.4f} °C (Galat: {abs(yt-n_eval):.4f} °C)")
        # Menampilkan prediksi Lagrange dan galat absolutnya dengan empat angka di belakang koma.
        print(f" > Lagrange : P_n({int(xt)}) = {l_eval:.4f} °C (Galat: {abs(yt-l_eval):.4f} °C)")
        # Menampilkan prediksi linear dan galat absolutnya dengan empat angka di belakang koma.
        print(f" > Linear   : P_1({int(xt)}) = {lin_eval:.4f} °C (Galat: {abs(yt-lin_eval):.4f} °C)")
    # Mencetak baris kosong setelah seluruh hasil uji manual ditampilkan.
    print()

# Menjalankan simulasi untuk setiap panjang celah dengan memilih posisi awal celah secara acak.
# Jumlah simpul kiri dan kanan berlaku untuk seluruh percobaan.
def simulasi_acak(df, daftar_celah, titik_kiri, titik_kanan, jumlah_percobaan):
    # Menetapkan seed acak ke 42 agar posisi yang dipilih dapat diulang dengan data dan pengaturan yang sama.
    np.random.seed(42)
    # Mengambil seluruh nomor hari sebagai array untuk dipilih berdasarkan indeks posisi.
    x_all = df["Hari_Ke"].values
    # Mengambil seluruh suhu T2M sebagai array dengan urutan yang sama seperti nomor hari.
    y_all = df["T2M (°C)"].values
    # Menyimpan jumlah baris untuk membatasi posisi celah yang bisa dipilih.
    n_data = len(df)

    # Menampilkan judul simulasi dengan jumlah percobaan yang diminta serta jumlah simpul kiri dan kanan.
    print(f"\n=== SIMULASI {jumlah_percobaan} PERCOBAAN ACAK ({titik_kiri} Simpul Kiri, {titik_kanan} Simpul Kanan) ===")
    # Menampilkan judul kolom rekap MAE dan waktu. Tanda < meratakan teks ke kiri pada lebar kolom yang ditentukan.
    print(f"{'Celah':<8} {'MAE Newton':<15} {'MAE Lagrange':<15} {'MAE Linear':<15} {'Waktu Newton':<15} {'Waktu Lagrange':<15}")

    # Menjalankan satu rangkaian simulasi untuk setiap panjang celah yang dipilih.
    for celah in daftar_celah:
        # Menetapkan posisi awal terkecil yang masih menyisakan cukup simpul di kiri celah.
        batas_bawah = titik_kiri
        # Menetapkan posisi awal terbesar yang masih muat untuk celah beserta semua simpul di kanannya.
        batas_atas = n_data - celah - titik_kanan
        
        # Mencegah error jika ukuran percobaan lebih besar dari data yang tersedia
        # Memakai jumlah yang lebih kecil antara percobaan yang diminta dan jumlah posisi awal yang tersedia.
        # Penambahan 1 membuat batas atas ikut dihitung.
        ukuran_sampel = min(jumlah_percobaan, batas_atas - batas_bawah + 1)
        
        # Memilih indeks awal celah secara acak dari rentang yang valid.
        # replace=False memastikan satu indeks awal diambil paling banyak sekali untuk panjang celah ini.
        posisi_acak = np.random.choice(range(batas_bawah, batas_atas + 1), size=ukuran_sampel, replace=False)

        # Menyiapkan daftar galat absolut untuk Newton, Lagrange, dan linear pada panjang celah ini.
        galat_newton, galat_lagrange, galat_linear = [], [], []
        # Memulai penghitungan total waktu Newton dan Lagrange dari nol detik.
        waktu_newton, waktu_lagrange = 0.0, 0.0

        # Menjalankan satu percobaan untuk setiap posisi awal celah yang terpilih.
        for idx_mulai in posisi_acak:
            # Menggabungkan indeks simpul sebelum dan sesudah celah pada percobaan ini.
            idx_sampel = list(range(idx_mulai - titik_kiri, idx_mulai)) + list(range(idx_mulai + celah, idx_mulai + celah + titik_kanan))
            # Menyusun indeks semua hari di dalam celah yang akan diprediksi.
            idx_target = list(range(idx_mulai, idx_mulai + celah))

            # Mengambil nomor hari dari simpul yang dipakai sebagai nilai x sampel.
            xs = x_all[idx_sampel]
            # Mengambil suhu dari simpul yang sama sebagai nilai y sampel.
            ys = y_all[idx_sampel]
            # Mengambil daftar nomor hari di dalam celah untuk mengevaluasi ketiga metode.
            xt_list = x_all[idx_target]
            # Mengambil daftar suhu asli dalam celah untuk membandingkan hasil prediksi setiap metode.
            yt_list = y_all[idx_target]

            # Mencatat waktu awal sesaat sebelum perhitungan Newton.
            t0 = time.perf_counter()
            # Menghitung koefisien Newton sekali untuk celah ini. Variabel _ menampung tabel yang tidak digunakan.
            koef, _ = koefisien_newton(xs, ys)
            # Membentuk daftar prediksi Newton dengan mengevaluasi polinomial untuk setiap hari target.
            pred_n = [evaluasi_newton(xs, koef, xt) for xt in xt_list]
            # Menambahkan durasi pembentukan koefisien dan evaluasi Newton ke total waktu Newton.
            waktu_newton += (time.perf_counter() - t0)

            # Mencatat waktu awal untuk perhitungan Lagrange pada percobaan ini.
            t0 = time.perf_counter()
            # Membentuk daftar prediksi Lagrange dengan menghitung interpolasi untuk setiap hari target.
            pred_l = [interpolasi_lagrange(xs, ys, xt) for xt in xt_list]
            # Menambahkan durasi seluruh prediksi Lagrange pada percobaan ini ke total waktu Lagrange.
            waktu_lagrange += (time.perf_counter() - t0)

            # Membentuk daftar prediksi linear untuk setiap hari target. Rekap waktu di kode ini mencakup Newton dan Lagrange.
            pred_lin = [interpolasi_linear(xs, ys, xt) for xt in xt_list]

            # Menghitung selisih absolut suhu asli dan prediksi Newton per hari.
            # extend menambahkan setiap nilai galat ke daftar gabungan dari seluruh percobaan.
            galat_newton.extend(np.abs(yt_list - pred_n))
            # Menambahkan galat absolut Lagrange untuk semua hari pada celah ini ke daftar galat Lagrange.
            galat_lagrange.extend(np.abs(yt_list - pred_l))
            # Menambahkan galat absolut linear untuk semua hari pada celah ini ke daftar galat linear.
            galat_linear.extend(np.abs(yt_list - pred_lin))

        # Mencetak satu baris rekap untuk panjang celah ini.
        # Potongan f-string yang bersebelahan digabung menjadi satu teks di dalam print.
        print(
            # Menulis panjang celah pada kolom selebar minimal delapan karakter dengan rata kiri.
            f"{celah:<8} "
            # Menghitung MAE Newton sebagai rata-rata galat absolut semua hari target dari seluruh percobaan.
            # Format 15.2f menampilkan dua angka di belakang koma dengan lebar kolom minimal 15 karakter.
            f"{np.mean(galat_newton):<15.2f} "
            # Menampilkan MAE Lagrange dari seluruh galat absolut yang dikumpulkan untuk panjang celah ini.
            f"{np.mean(galat_lagrange):<15.2f} "
            # Menampilkan MAE linear dari seluruh galat absolut yang dikumpulkan untuk panjang celah ini.
            f"{np.mean(galat_linear):<15.2f} "
            # Mengalikan total waktu Newton dalam detik dengan 1000 agar ditampilkan dalam milidetik.
            f"{waktu_newton * 1000:<15.2f} "
            # Mengalikan total waktu Lagrange dalam detik dengan 1000 agar ditampilkan dalam milidetik.
            f"{waktu_lagrange * 1000:<15.2f}"
        # Menutup pemanggilan print untuk baris rekap panjang celah ini.
        )
    # Mencetak baris kosong setelah seluruh panjang celah selesai diproses.
    print()

# Menjalankan blok utama hanya ketika file ini dijalankan langsung.
if __name__ == "__main__":
    # Menampilkan judul program interpolasi suhu udara T2M di terminal.
    print("=== PROGRAM INTERPOLASI SUHU UDARA (T2M) ===")
    # Mencoba memuat data dalam blok yang dapat menangani kesalahan jika file tidak ditemukan.
    try:
        # Memuat lembar Data_Harian dari file T2M 2025.xlsx dan menyimpan hasilnya dalam data_suhu.
        data_suhu = muat_data("T2M 2025.xlsx", "Data_Harian")
        # Menampilkan pesan bahwa data berhasil dimuat. Angka 365 tertulis tetap pada pesan.
        print("Dataset berhasil dimuat (365 hari).")
    # Menangani FileNotFoundError dari blok pemuatan data.
    except FileNotFoundError:
        # Menampilkan pesan yang meminta pengguna memeriksa lokasi file Excel.
        print("Error: File 'T2M 2025.xlsx' tidak ditemukan di folder yang sama.")
        # Menghentikan program karena data suhu diperlukan oleh kedua pilihan pengujian.
        sys.exit()

    # Mengulang tampilan menu hingga pengguna memilih keluar.
    while True:
        # Menampilkan garis pembuka untuk membatasi tampilan menu.
        print("===============================================")
        # Menampilkan judul daftar pilihan menu.
        print("PILIHAN MENU:")
        # Menampilkan opsi 1 untuk menguji satu celah dengan posisi yang dipilih pengguna.
        print("1. Uji Satu Kasus (Untuk pembuktian manual)")
        # Menampilkan opsi 2 untuk mensimulasikan celah pada posisi yang diambil secara acak.
        print("2. Simulasi Acak (Untuk tabel rekapitulasi)")
        # Menampilkan opsi 3 untuk menghentikan program.
        print("3. Keluar Program")
        # Menampilkan garis penutup menu sebelum meminta pilihan.
        print("===============================================")
        
        # Membaca pilihan sebagai teks dan menyimpannya dalam variabel pilihan.
        pilihan = input("Pilih menu (1/2/3): ")
        
        # Menjalankan cabang uji manual ketika pengguna mengetik 1.
        if pilihan == '1':
            # Menampilkan judul menu uji satu kasus.
            print("\n--- MENU 1: UJI SATU KASUS ---")
            # Mencoba membaca masukan dan menjalankan uji satu kasus dalam blok yang menangani ValueError.
            try:
                # Membaca nomor hari pertama pada celah dan mengubahnya menjadi bilangan bulat.
                input_hari = int(input("Masukkan hari mulai celah (contoh: 45)    : "))
                # Membaca banyaknya hari di dalam celah dan mengubahnya menjadi bilangan bulat.
                input_celah = int(input("Masukkan panjang celah (contoh: 2)        : "))
                # Membaca jumlah simpul sampel di sebelah kiri celah sebagai bilangan bulat.
                input_kiri = int(input("Masukkan jumlah simpul di KIRI (contoh: 2)  : "))
                # Membaca jumlah simpul sampel di sebelah kanan celah sebagai bilangan bulat.
                input_kanan = int(input("Masukkan jumlah simpul di KANAN (contoh: 2) : "))
                # Menjalankan uji satu kasus dengan data suhu dan empat pengaturan dari pengguna.
                uji_satu_kasus(data_suhu, input_hari, input_celah, input_kiri, input_kanan)
            # Menangani ValueError dari blok uji manual, misalnya saat teks masukan gagal dikonversi dengan int().
            except ValueError:
                # Menampilkan pesan bahwa masukan untuk uji manual harus berupa bilangan bulat.
                print("Error: Input harus berupa angka bulat.")
        
        # Menjalankan cabang simulasi acak ketika pengguna mengetik 2.
        elif pilihan == '2':
            # Menampilkan judul menu simulasi percobaan acak.
            print("\n--- MENU 2: SIMULASI PERCOBAAN ACAK ---")
            # Mencoba membaca pengaturan dan menjalankan simulasi dalam blok yang menangani ValueError.
            try:
                # Membaca jumlah percobaan sebagai teks agar pengguna dapat mengosongkan masukan.
                input_percobaan_str = input("Masukkan jumlah percobaan (tekan Enter untuk default 200) : ")
                # Memeriksa apakah teks masih berisi karakter setelah spasi di awal dan akhir dibuang.
                # Jika ada isinya, mengubah masukan menjadi bilangan bulat. Jika kosong, memakai 200.
                input_percobaan = int(input_percobaan_str) if input_percobaan_str.strip() else 200
                
                # Membaca jumlah simpul kiri yang akan digunakan dalam setiap percobaan.
                input_kiri = int(input("Masukkan jumlah simpul KIRI (contoh: 2)                     : "))
                # Membaca jumlah simpul kanan yang akan digunakan dalam setiap percobaan.
                input_kanan = int(input("Masukkan jumlah simpul KANAN (contoh: 2)                    : "))
                
                # Membaca daftar panjang celah yang ditulis sebagai teks dan dipisahkan oleh koma.
                input_celah_str = input("Masukkan daftar celah dipisah koma (tekan Enter untuk 1,2,3,5,7,14): ")
                # Memeriksa apakah masukan daftar celah memiliki isi setelah spasi di awal dan akhir dibuang.
                if input_celah_str.strip():
                    # Memisahkan teks berdasarkan koma, membuang spasi pada tiap bagian, dan mengubahnya menjadi daftar bilangan bulat.
                    daftar_celah_uji = [int(x.strip()) for x in input_celah_str.split(',')]
                # Menjalankan cabang nilai bawaan jika masukan kosong atau hanya berisi spasi.
                else:
                    # Memakai panjang celah bawaan 1, 2, 3, 5, 7, dan 14 hari.
                    daftar_celah_uji = [1, 2, 3, 5, 7, 14]
                    
                # Menjalankan simulasi dengan data suhu, daftar panjang celah, jumlah simpul, dan jumlah percobaan.
                simulasi_acak(data_suhu, daftar_celah_uji, titik_kiri=input_kiri, titik_kanan=input_kanan, jumlah_percobaan=input_percobaan)
            # Menangani ValueError dari blok simulasi, misalnya jika ada masukan yang tidak dapat diubah menjadi bilangan bulat.
            except ValueError:
                # Menampilkan pesan untuk memeriksa format angka yang dimasukkan.
                print("Error: Input tidak valid. Pastikan format angka benar.")
                
        # Menjalankan cabang keluar ketika pengguna mengetik 3.
        elif pilihan == '3':
            # Menampilkan pesan penutup sebelum keluar dari program.
            print("\nKeluar dari program. Terima kasih!")
            # Menghentikan perulangan menu sehingga eksekusi mencapai akhir program.
            break
            
        # Menangani pilihan yang tidak cocok dengan 1, 2, atau 3.
        else:
            # Menampilkan pilihan yang valid sebelum perulangan kembali ke menu.
            print("\nPilihan tidak valid. Silakan ketik angka 1, 2, atau 3.")