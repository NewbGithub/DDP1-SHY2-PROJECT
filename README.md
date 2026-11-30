# Untungin 

Aplikasi pencatat keuangan sederhana, cepat, dan visual untuk membantu pelaku usaha kecil mengetahui apakah usahanya **untung atau rugi**.

Dikembangkan sebagai proyek akhir mata kuliah **Dasar-Dasar Pemrograman 1** — Kelompok SHY_Kelompok2.

> **Status:** kerangka awal (skeleton). Struktur file, konstanta, dan placeholder fungsi sudah disiapkan; implementasi fitur akan dilengkapi secara bertahap.

---

## Latar Belakang

Banyak pelaku usaha kecil belum terbiasa mencatat keuangan setiap hari. Mereka biasanya hanya mengandalkan ingatan tentang uang yang masuk dan keluar, tanpa menyimpan catatan yang rapi. Akibatnya, pemilik usaha sering tidak mengetahui apakah usahanya benar-benar mendapat untung atau justru mengalami kerugian.

Masalah lain yang sering terjadi adalah **pencatatan biaya yang tidak lengkap**. Biaya pembelian barang, transportasi, gaji, listrik, atau biaya lain kadang tidak dicatat. Ketika penjualan terlihat banyak, pemilik usaha bisa merasa untung — padahal setelah seluruh biaya dihitung, keuntungannya kecil atau bahkan rugi.

Selain itu, data penjualan dan biaya yang tersebar di buku catatan, WhatsApp, atau ingatan pemilik usaha sulit untuk dianalisis. Pemilik usaha membutuhkan cara yang sederhana untuk melihat perkembangan keuangan usahanya setiap minggu atau setiap bulan.

## Ide Solusi

**Untungin** menyediakan formulir pencatatan singkat yang bisa diisi dalam beberapa ketukan, dengan kategori yang sudah disesuaikan dengan jenis usaha:

- **Warung** — belanja stok, listrik, upah
- **Nelayan** — BBM, es batu, perbaikan alat tangkap

Kategori biaya yang sudah tersedia juga mengingatkan pengguna akan pengeluaran yang sering terlewat, sehingga pencatatan biaya menjadi lebih lengkap dan keuntungan yang dihitung benar-benar mencerminkan kondisi usaha — bukan sekadar terlihat besar dari penjualan. Semua data dikumpulkan di satu tempat.

## Fitur Utama

Aplikasi Untungin memiliki tiga fitur inti yang dirancang agar bisa dipakai oleh siapa saja, termasuk pemilik usaha yang tidak terbiasa dengan aplikasi akuntansi.

### 1. Input penjualan dan biaya harian

Pengguna mencatat uang masuk dan uang keluar setiap hari melalui formulir yang singkat: **nominal, kategori, tanggal**, dan catatan tambahan bila perlu. Kategori sudah disediakan sesuai jenis usaha — misalnya penjualan barang, belanja stok, listrik, dan upah untuk warung, atau hasil tangkapan, BBM, es batu, dan perbaikan alat tangkap untuk nelayan. Pengguna juga bisa menambah kategori sendiri.

Tujuannya agar pencatatan selesai dalam beberapa ketukan, sehingga tidak mengganggu aktivitas usaha dan mudah dijadikan kebiasaan.

### 2. Perhitungan laba bersih otomatis

Setelah data dimasukkan, aplikasi langsung menghitung laba bersih (**total pendapatan − total biaya**) untuk periode harian, mingguan, dan bulanan. Hasilnya ditampilkan dengan bahasa sehari-hari, seperti:

> "Hari ini untung Rp150.000"
> "Minggu ini rugi Rp80.000"

disertai warna **hijau untuk untung** dan **merah untuk rugi**. Dengan begitu, pemilik usaha tidak perlu menghitung manual dan bisa langsung tahu kondisi usahanya — termasuk saat omzet terlihat besar tetapi untungnya ternyata kecil karena biaya yang tinggi.

### 3. Grafik per minggu atau bulan

Data harian dikelompokkan menjadi data mingguan dan bulanan, lalu divisualisasikan dalam grafik batang atau garis. Grafik menampilkan tren **pendapatan, biaya, dan laba** dari waktu ke waktu, sehingga pemilik usaha bisa melihat hari tersibuk, bulan paling menguntungkan, atau musim sepi.

- Bagi **nelayan**, pola ini berguna untuk menyiapkan dana sebelum musim paceklik.
- Bagi **pemilik warung**, pola ini membantu menentukan kapan perlu menambah stok.

## Tech Stack

Aplikasi dikembangkan dengan **Python**, memadukan fondasi materi perkuliahan (OOP, modules, struktur data dasar, exception handling) dengan konsep dan pustaka baru di luar silabus DDP 1:

| Teknologi | Kegunaan |
| --- | --- |
| **Streamlit** | Antarmuka web interaktif untuk formulir pencatatan transaksi dan kartu indikator untung/rugi |
| **sqlite3** | Penyimpanan permanen riwayat transaksi dan daftar kategori usaha melalui kueri SQL |
| **pandas** | Manipulasi dan agregasi data tabular (grouping) transaksi harian menjadi rekap mingguan dan bulanan |
| **Plotly** | Visualisasi grafik batang atau garis interaktif untuk tren pendapatan, biaya, dan laba bersih |

## Struktur Proyek

```text
DDP1-SHY2-PROJECT/
├── app.py                     # Antarmuka web Streamlit (kerangka)
├── models.py                  # Struktur data transaksi & kategori usaha
├── database.py                # Koneksi, skema, dan operasi sqlite3
├── analytics.py               # Agregasi data & perhitungan laba bersih
├── charts.py                  # Pembuatan grafik tren keuangan
├── requirements.txt           # Daftar dependensi
└── README.md                  # Dokumentasi proyek
```

## Cara Menjalankan

```bash
# 1. Clone repositori
git clone https://github.com/NewbGithub/DDP1-SHY2-PROJECT.git
cd DDP1-SHY2-PROJECT

# 2. Buat dan aktifkan virtual environment (opsional, disarankan)
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # macOS / Linux

# 3. Instal dependensi
pip install -r requirements.txt

# 4. Jalankan aplikasi
streamlit run app.py
```

Aplikasi akan terbuka otomatis di browser pada `http://localhost:8501`.

## Tim Pengembang

| Nama | NPM | Peran |
| --- | --- | --- |
| **Avatar Benedict Sengkey** | 2606748080 | Lead Programmer — Arsitektur Inti, Basis Data & Integrasi (`models.py`, `database.py`) |
| **Arrivany Putri Khairunnisa Indrawan** | 2606858941 | Desain Web & Antarmuka Pengguna (`app.py`) |
| **Andi Naurah Akifah Sardiah** | 2606887462 | Agregasi Data & Visualisasi Grafik (`analytics.py`, `charts.py`) |

### Rincian Tanggung Jawab

**Avatar Benedict Sengkey — Lead Programmer**
Memimpin perancangan arsitektur kode dan manajemen repositori GitHub, menerapkan konsep pemrograman berorientasi objek (OOP) dan modularisasi dari materi kelas untuk struktur data transaksi serta kategori usaha (warung dan nelayan), mengelola penyimpanan data permanen menggunakan `sqlite3`, serta mengintegrasikan seluruh modul dengan validasi input dan penanganan exception.

**Arrivany Putri Khairunnisa Indrawan — Desain Web & Antarmuka Pengguna**
Merancang tata letak, skema warna, dan tampilan visual web aplikasi menggunakan Streamlit agar sederhana dan mudah digunakan pelaku usaha, membangun formulir input penjualan dan biaya harian yang ringkas, serta menampilkan kartu ringkasan status untung atau rugi harian, mingguan, dan bulanan dengan indikator warna hijau dan merah.

**Andi Naurah Akifah Sardiah — Agregasi Data & Visualisasi Grafik**
Mengolah data transaksi harian menggunakan `pandas` untuk mengelompokkan catatan dan menghitung total pendapatan, total biaya, serta laba bersih otomatis pada periode harian, mingguan, dan bulanan, serta membuat visualisasi grafik batang atau garis interaktif menggunakan Plotly untuk menampilkan tren keuangan usaha.
