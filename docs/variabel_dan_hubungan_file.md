# Variabel dan Hubungan Antar-File Proyek Untungin

## Tentang Dokumen

Dokumen ini merangkum seluruh variabel level modul, konstanta, atribut kelas, parameter fungsi, variabel lokal penting, serta hubungan antar-file di proyek **Untungin** — aplikasi pencatat keuangan harian untuk warung dan nelayan.

Dokumen disusun untuk membantu pemahaman kode, persiapan presentasi, dan pembuatan video demo. Isinya disinkronkan dengan kondisi kode di repositori saat ini. Beberapa fitur masih berupa kerangka dan ditandai sebagai **placeholder** atau **TODO** agar tidak tertukar dengan fitur yang sudah berjalan.

**Status singkat kode saat ini:**

| File | Kondisi umum |
|---|---|
| `models.py` | Konstanta, kelas `Transaction`, validasi dasar, dan konversi ke dictionary sudah berjalan |
| `database.py` | Koneksi, skema, CRUD transaksi, kategori kustom, dan seed data sudah berjalan |
| `analytics.py` | Konversi DataFrame, total keuangan, periode, dan status untung/rugi sudah berjalan; agregasi tren masih placeholder |
| `charts.py` | Pembuatan grafik tren dengan Plotly sudah berjalan jika DataFrame tren tersedia |
| `app.py` | Kerangka antarmuka Streamlit sudah tampil; integrasi database, ringkasan nyata, dan grafik masih placeholder |

> Catatan: `database.py` sudah menyediakan fungsi `delete_transaction()` untuk menghapus transaksi berdasarkan ID.

---

## 1. Daftar Variabel per File

### 1.1 `models.py`

File ini menjadi sumber definisi data utama: jenis usaha, jenis transaksi, kategori bawaan, dan struktur satu transaksi.

#### Variabel Level Modul & Konstanta

| Nama | Nilai / Tipe | Kegunaan |
|---|---|---|
| `BUSINESS_TYPES` | `tuple[str, ...]` = `("warung", "nelayan")` | Nilai baku jenis usaha yang dipakai untuk validasi dan penyimpanan di database |
| `BUSINESS_LABELS` | `dict[str, str]` | Memetakan kode jenis usaha ke label tampilan: `"warung"` → `"Warung"`, `"nelayan"` → `"Nelayan"` |
| `TX_TYPE_INCOME` | `str` = `"pemasukan"` | Penanda transaksi uang masuk |
| `TX_TYPE_EXPENSE` | `str` = `"biaya"` | Penanda transaksi uang keluar atau pengeluaran |
| `TX_TYPES` | `tuple[str, ...]` = `(TX_TYPE_INCOME, TX_TYPE_EXPENSE)` | Daftar jenis transaksi yang diizinkan |
| `TX_TYPE_LABELS` | `dict[str, str]` | Memetakan jenis transaksi ke label tampilan: `"pemasukan"` → `"Pemasukan"`, `"biaya"` → `"Biaya"` |
| `DEFAULT_CATEGORIES` | `dict[str, dict[str, tuple[str, ...]]]` | Kategori bawaan berdasarkan jenis usaha, lalu jenis transaksi |

Isi `DEFAULT_CATEGORIES`:

| `business_type` | `tx_type` | Kategori bawaan |
|---|---|---|
| `"warung"` | `"pemasukan"` | `"Penjualan Barang"` |
| `"warung"` | `"biaya"` | `"Belanja Stok"`, `"Listrik"`, `"Upah"` |
| `"nelayan"` | `"pemasukan"` | `"Hasil Tangkapan"` |
| `"nelayan"` | `"biaya"` | `"BBM"`, `"Es Batu"`, `"Perbaikan Alat Tangkap"` |

#### Atribut Kelas `Transaction`

`Transaction` adalah `dataclass` yang merepresentasikan satu baris transaksi keuangan.

| Atribut | Tipe | Nilai bawaan | Keterangan |
|---|---|---|---|
| `date` | `datetime.date` | wajib diisi | Tanggal terjadinya transaksi |
| `tx_type` | `str` | wajib diisi | Jenis transaksi: `"pemasukan"` atau `"biaya"` |
| `category` | `str` | wajib diisi | Nama kategori, misalnya `"Penjualan Barang"` atau `"BBM"` |
| `amount` | `int` | wajib diisi | Nominal rupiah; harus lebih besar dari `0` |
| `business_type` | `str` | wajib diisi | Jenis usaha: `"warung"` atau `"nelayan"` |
| `note` | `str` | `""` | Catatan tambahan transaksi |
| `id` | `Optional[int]` | `None` | ID baris di database; `None` sebelum transaksi disimpan |

#### Metode `Transaction.validate(self) -> None`

- **Parameter:** `self` — referensi ke objek `Transaction` yang sedang divalidasi.
- **Nilai kembali:** tidak mengembalikan nilai.
- **Variabel lokal:** tidak ada.
- **Aturan validasi:**
  - `business_type` harus ada di `BUSINESS_TYPES`.
  - `tx_type` harus ada di `TX_TYPES`.
  - `category` tidak boleh kosong atau hanya berisi spasi.
  - `amount` harus lebih besar dari `0`.
- **Error:** melempar `ValueError` jika salah satu aturan dilanggar.
- **TODO:** validasi tambahan seperti menolak tanggal di masa depan atau membatasi nominal maksimum belum dibuat.

#### Metode `Transaction.to_dict(self) -> dict[str, object]`

- **Parameter:** `self` — objek `Transaction` yang akan diubah.
- **Nilai kembali:** `dict` dengan kunci `id`, `date`, `tx_type`, `category`, `amount`, `note`, dan `business_type`.
- **Format tanggal:** `date` diubah menjadi string ISO `YYYY-MM-DD`.
- **Variabel lokal:** tidak ada.

#### Fungsi `get_default_categories(business_type: str, tx_type: str) -> tuple[str, ...]`

- **Parameter:**
  - `business_type`: jenis usaha yang dicari, yaitu `"warung"` atau `"nelayan"`.
  - `tx_type`: jenis transaksi yang dicari, yaitu `"pemasukan"` atau `"biaya"`.
- **Nilai kembali:** tuple nama kategori bawaan; tuple kosong `()` jika kombinasi tidak dikenal.
- **Variabel lokal:** tidak ada.
- **Sumber data:** `DEFAULT_CATEGORIES`.

---

### 1.2 `database.py`

File ini mengurus koneksi SQLite, skema tabel, operasi CRUD transaksi, pengelolaan kategori kustom, dan pengisian data contoh.

#### Variabel Level Modul & Skema SQL

| Nama | Nilai / Tipe | Kegunaan |
|---|---|---|
| `DB_NAME` | `str` = `"untungin.db"` | Nama berkas database SQLite bawaan |
| `SCHEMA_TRANSACTIONS` | `str` | Perintah `CREATE TABLE IF NOT EXISTS transactions` untuk tabel transaksi |
| `SCHEMA_CATEGORIES` | `str` | Perintah `CREATE TABLE IF NOT EXISTS categories` untuk tabel kategori |
| `SCHEMA_INDEXES` | `str` | Perintah `CREATE INDEX IF NOT EXISTS` untuk indeks tanggal dan jenis usaha |

**Kolom `transactions`:**

| Kolom | Tipe SQL | Keterangan |
|---|---|---|
| `id` | `INTEGER PRIMARY KEY AUTOINCREMENT` | ID unik transaksi |
| `date` | `TEXT NOT NULL` | Tanggal transaksi, disimpan sebagai teks |
| `tx_type` | `TEXT NOT NULL` | `CHECK` hanya `pemasukan` atau `biaya` |
| `category` | `TEXT NOT NULL` | Nama kategori |
| `amount` | `INTEGER NOT NULL` | `CHECK amount > 0` |
| `note` | `TEXT NOT NULL DEFAULT ''` | Catatan tambahan |
| `business_type` | `TEXT NOT NULL` | `CHECK` hanya `warung` atau `nelayan` |
| `created_at` | `TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP` | Waktu baris dibuat |

**Kolom `categories`:**

| Kolom | Tipe SQL | Keterangan |
|---|---|---|
| `id` | `INTEGER PRIMARY KEY AUTOINCREMENT` | ID unik kategori |
| `business_type` | `TEXT NOT NULL` | `CHECK` hanya `warung` atau `nelayan` |
| `tx_type` | `TEXT NOT NULL` | `CHECK` hanya `pemasukan` atau `biaya` |
| `name` | `TEXT NOT NULL` | Nama kategori |
| `is_default` | `INTEGER NOT NULL DEFAULT 0` | `1` untuk kategori bawaan, `0` untuk kategori kustom |
| `UNIQUE (business_type, tx_type, name)` | — | Mencegah kategori duplikat untuk kombinasi yang sama |

**Indeks yang dibuat:**

- `idx_transactions_date` pada kolom `date`.
- `idx_transactions_business_type` pada kolom `business_type`.

#### Fungsi `get_connection(db_path: str = DB_NAME) -> sqlite3.Connection`

- **Parameter:**
  - `db_path`: lokasi atau nama berkas SQLite; nilai bawaan `DB_NAME`.
- **Variabel lokal:**
  - `connection`: objek `sqlite3.Connection` hasil `sqlite3.connect(db_path)`.
- **Pengaturan:**
  - `connection.row_factory = sqlite3.Row` agar hasil kueri bisa diakses seperti dictionary.
  - `PRAGMA foreign_keys = ON` untuk mengaktifkan pengecekan foreign key.
- **Nilai kembali:** objek `sqlite3.Connection`.
- **Catatan:** pemanggil bertanggung jawab menutup koneksi dengan `connection.close()`.

#### Fungsi `init_db(connection: sqlite3.Connection) -> None`

- **Parameter:** `connection` — koneksi SQLite aktif.
- **Nilai kembali:** tidak ada.
- **Variabel lokal:** tidak ada.
- **Proses:**
  - Menjalankan `SCHEMA_TRANSACTIONS`.
  - Menjalankan `SCHEMA_CATEGORIES`.
  - Menjalankan `SCHEMA_INDEXES` melalui `executescript()`.
- **Catatan:** `with connection:` dipakai agar perubahan di-commit otomatis.

#### Fungsi `save_transaction(connection: sqlite3.Connection, transaction: Transaction) -> int`

- **Parameter:**
  - `connection`: koneksi SQLite aktif.
  - `transaction`: objek `Transaction` yang akan disimpan.
- **Nilai kembali:** `int` ID baris baru dari database.
- **Variabel lokal:**
  - `cursor`: objek `sqlite3.Cursor` hasil `connection.execute()`.
- **Proses:**
  - Memanggil `transaction.validate()` terlebih dahulu.
  - Menjalankan `INSERT INTO transactions` untuk kolom `date`, `tx_type`, `category`, `amount`, `note`, dan `business_type`.
  - Mengubah `transaction.date` menjadi string ISO `YYYY-MM-DD`.
  - Memanggil `connection.commit()`.
  - Mengembalikan `int(cursor.lastrowid)`.

#### Fungsi `get_transactions(connection, business_type=None, start_date=None, end_date=None) -> list[dict]`

- **Parameter:**
  - `connection`: koneksi SQLite aktif.
  - `business_type`: filter jenis usaha opsional (`"warung"` atau `"nelayan"`).
  - `start_date`: batas tanggal awal opsional, format `YYYY-MM-DD`; dipakai sebagai `date >= ?`.
  - `end_date`: batas tanggal akhir opsional, format `YYYY-MM-DD`; dipakai sebagai `date <= ?`.
- **Variabel lokal:**
  - `query`: string kueri `SELECT` yang disusun bertahap.
  - `conditions`: list potongan klausa `WHERE`.
  - `params`: list nilai parameter untuk kueri.
  - `cursor`: kursor hasil eksekusi kueri.
  - `columns`: daftar nama kolom dari `cursor.description`.
- **Nilai kembali:** `list[dict]` transaksi, diurutkan berdasarkan `date DESC, id DESC`.
- **Catatan:** hasilnya sudah kompatibel dengan `analytics.transactions_to_dataframe()`.

#### Fungsi `delete_transaction(connection: sqlite3.Connection, transaction_id: int) -> bool`

- **Parameter:**
  - `connection`: koneksi SQLite aktif.
  - `transaction_id`: ID transaksi yang akan dihapus.
- **Nilai kembali:**
  - `True` jika ada baris yang terhapus.
  - `False` jika ID tidak ditemukan.
- **Variabel lokal:**
  - `cursor`: kursor hasil `DELETE FROM transactions WHERE id = ?`.
- **Proses:** menjalankan `DELETE`, memanggil `connection.commit()`, lalu memeriksa `cursor.rowcount > 0`.

#### Fungsi `add_custom_category(connection, business_type, tx_type, name) -> int`

- **Parameter:**
  - `connection`: koneksi SQLite aktif.
  - `business_type`: jenis usaha tujuan kategori kustom.
  - `tx_type`: jenis transaksi tujuan kategori kustom.
  - `name`: nama kategori baru.
- **Nilai kembali:** `int` ID kategori baru.
- **Variabel lokal:**
  - `clean_name`: nama kategori setelah `strip()`.
  - `cursor`: kursor hasil `INSERT`.
- **Validasi:**
  - `business_type` harus ada di `BUSINESS_TYPES`.
  - `tx_type` harus ada di `TX_TYPES`.
  - `name.strip()` tidak boleh kosong.
- **Proses:**
  - Menyimpan ke tabel `categories` dengan `is_default = 0`.
  - Memanggil `connection.commit()`.
  - Menangkap `sqlite3.IntegrityError` jika kategori duplikat dan mengubahnya menjadi `ValueError` berbahasa Indonesia.
- **Error:** `ValueError` untuk input tidak valid atau kategori duplikat.

#### Fungsi `get_categories(connection, business_type, tx_type=None) -> list[str]`

- **Parameter:**
  - `connection`: koneksi SQLite aktif.
  - `business_type`: jenis usaha yang ingin diambil kategorinya.
  - `tx_type`: filter jenis transaksi opsional.
- **Nilai kembali:** `list[str]` nama kategori tanpa duplikat.
- **Variabel lokal:**
  - `jenis_transaksi`: tuple jenis transaksi yang dipakai; berisi `tx_type` saja atau seluruh `TX_TYPES`.
  - `default_categories`: list kategori bawaan dari `DEFAULT_CATEGORIES`.
  - `query`, `params`: kueri dan parameter untuk mengambil kategori kustom.
  - `custom_categories`: list nama kategori kustom dari database.
  - `hasil`: list akhir kategori tanpa duplikat.
  - `sudah_ada`: `set` penanda kategori yang sudah dimasukkan.
- **Validasi:** `business_type` harus valid; `tx_type` juga harus valid jika diisi.
- **Proses:** menggabungkan kategori bawaan dan kustom, lalu menghilangkan duplikat dengan mempertahankan urutan kemunculan pertama.

#### Fungsi `seed_example_data(connection: sqlite3.Connection) -> int`

- **Parameter:** `connection` — koneksi SQLite yang sudah diinisialisasi.
- **Nilai kembali:** jumlah transaksi contoh yang berhasil dimasukkan; `0` jika tabel `transactions` sudah berisi data.
- **Variabel lokal:**
  - `jumlah_awal`: jumlah baris transaksi sebelum seed.
  - `hari_ini`: tanggal acuan `date.today()`.
  - `contoh_data`: list tuple berisi offset hari, jenis usaha, jenis transaksi, kategori, nominal, dan catatan.
  - `contoh_transaksi`: list objek `Transaction` yang dibentuk dari `contoh_data`.
- **Sifat idempoten:** jika tabel `transactions` sudah berisi data, fungsi langsung mengembalikan `0` tanpa menambah data.
- **Isi data:**
  - 24 transaksi contoh untuk `warung` dan `nelayan`.
  - Rentang empat hari terakhir, termasuk hari ini.
  - Mencakup hari untung, hari rugi, dan hari rugi meskipun omzet besar.
- **Proses:** seluruh transaksi divalidasi terlebih dahulu, lalu disimpan dengan `save_transaction()`.

---

### 1.3 `analytics.py`

File ini mengolah data transaksi menjadi DataFrame, menghitung total keuangan, menyaring periode, dan menyiapkan data tren.

#### Variabel Level Modul

| Nama | Nilai / Tipe | Kegunaan |
|---|---|---|
| `PERIOD_DAILY` | `str` = `"Harian"` | Nama periode harian |
| `PERIOD_WEEKLY` | `str` = `"Mingguan"` | Nama periode mingguan |
| `PERIOD_MONTHLY` | `str` = `"Bulanan"` | Nama periode bulanan |
| `PERIODS` | `tuple[str, ...]` = `(PERIOD_DAILY, PERIOD_WEEKLY, PERIOD_MONTHLY)` | Daftar semua pilihan periode |
| `REQUIRED_COLUMNS` | `list[str]` = `["date", "tx_type", "category", "amount", "note", "business_type"]` | Kolom standar DataFrame transaksi |
| `TREND_COLUMNS` | `list[str]` = `["periode", "pemasukan", "biaya", "laba_bersih"]` | Kolom standar DataFrame agregasi tren |

#### Fungsi `transactions_to_dataframe(rows: list[object]) -> pd.DataFrame`

- **Parameter:**
  - `rows`: list data mentah dari database, misalnya `sqlite3.Row` atau `dict`.
- **Variabel lokal:**
  - `data`: `pandas.DataFrame` yang dibentuk dari `rows`.
  - `column`: nama kolom saat iterasi `REQUIRED_COLUMNS`.
- **Proses:**
  - Jika `rows` kosong, mengembalikan DataFrame kosong dengan kolom `REQUIRED_COLUMNS`.
  - Mengubah setiap baris menjadi dictionary dengan `dict(row)`.
  - Menambahkan kolom yang belum ada dengan nilai `None`.
  - Mengubah `date` menjadi tipe datetime.
  - Mengubah `amount` menjadi numerik, mengisi nilai tidak valid dengan `0`, lalu menjadi `int`.
  - Mengembalikan DataFrame dengan urutan kolom `REQUIRED_COLUMNS`.
- **Nilai kembali:** `pandas.DataFrame`.

#### Fungsi `calculate_totals(data: pd.DataFrame) -> dict[str, int]`

- **Parameter:**
  - `data`: DataFrame transaksi, minimal memiliki kolom `tx_type` dan `amount`.
- **Variabel lokal:**
  - `total_pemasukan`: jumlah `amount` untuk `tx_type == "pemasukan"`.
  - `total_biaya`: jumlah `amount` untuk `tx_type == "biaya"`.
  - `laba_bersih`: `total_pemasukan - total_biaya`.
- **Nilai kembali:** dictionary `{"total_pemasukan": int, "total_biaya": int, "laba_bersih": int}`.
- **Kondisi khusus:** jika DataFrame kosong, mengembalikan semua nilai `0`.

#### Fungsi `get_profit_status(laba_bersih: int) -> tuple[str, str]`

- **Parameter:**
  - `laba_bersih`: nilai laba bersih.
- **Nilai kembali:** tuple `(label, warna)`:
  - `laba_bersih > 0` → `("Untung", "green")`.
  - `laba_bersih < 0` → `("Rugi", "red")`.
  - `laba_bersih == 0` → `("Impas", "gray")`.

#### Fungsi `get_period_range(period: str, reference_date: Optional[date] = None) -> tuple[date, date]`

- **Parameter:**
  - `period`: `"Harian"`, `"Mingguan"`, atau `"Bulanan"`.
  - `reference_date`: tanggal acuan opsional; jika tidak diisi, memakai `date.today()`.
- **Variabel lokal:**
  - `reference`: tanggal acuan efektif.
  - `start`: tanggal awal periode.
  - `end`: tanggal akhir periode.
  - `last_day`: jumlah hari terakhir pada bulan acuan saat menghitung periode bulanan.
- **Aturan:**
  - Harian: `start = end = reference`.
  - Mingguan: Senin sampai Minggu.
  - Bulanan: tanggal 1 sampai hari terakhir bulan tersebut.
- **Nilai kembali:** tuple `(start, end)` yang inklusif.
- **Error:** `ValueError` jika `period` tidak dikenal.

#### Fungsi `filter_by_period(data, period, reference_date=None) -> pd.DataFrame`

- **Parameter:**
  - `data`: DataFrame transaksi.
  - `period`: nama periode.
  - `reference_date`: tanggal acuan opsional.
- **Variabel lokal:**
  - `start`, `end`: batas tanggal dari `get_period_range()`.
  - `start_ts`, `end_ts`: batas dalam bentuk `pandas.Timestamp`; `end_ts` ditambah satu hari agar akhir hari ikut tercakup.
  - `tanggal`: Series tanggal yang dikonversi ke datetime.
  - `mask`: Series boolean penanda baris dalam rentang `[start_ts, end_ts)`.
- **Nilai kembali:** salinan DataFrame yang hanya berisi transaksi dalam periode tersebut.

#### Fungsi `get_period_summary(data, period, reference_date=None) -> dict[str, object]`

- **Parameter:**
  - `data`: DataFrame transaksi lengkap.
  - `period`: nama periode.
  - `reference_date`: tanggal acuan opsional.
- **Variabel lokal:**
  - `filtered`: hasil `filter_by_period()`.
  - `totals`: hasil `calculate_totals(filtered)`.
  - `status`, `color`: hasil `get_profit_status(totals["laba_bersih"])`.
  - `start`, `end`: hasil `get_period_range()`.
- **Nilai kembali:** dictionary berisi:
  - `total_pemasukan`
  - `total_biaya`
  - `laba_bersih`
  - `status`
  - `warna`
  - `periode`
  - `tanggal_awal`
  - `tanggal_akhir`

#### Fungsi `build_trend_dataframe(data: pd.DataFrame, period: str) -> pd.DataFrame`

- **Parameter:**
  - `data`: DataFrame transaksi dengan kolom `date`, `tx_type`, dan `amount`.
  - `period`: nama periode untuk pengelompokan tren.
- **Nilai kembali (rencana):** DataFrame dengan kolom `TREND_COLUMNS`, yaitu `periode`, `pemasukan`, `biaya`, dan `laba_bersih`.
- **Kondisi saat ini:** masih `NotImplementedError("build_trend_dataframe belum diimplementasikan.")`.
- **TODO:**
  - Mengelompokkan tanggal sesuai periode.
  - Menjumlahkan nominal per jenis transaksi.
  - Menghitung laba bersih per kelompok.
  - Mengurutkan hasil berdasarkan `periode`.

---

### 1.4 `charts.py`

File ini membuat grafik tren keuangan menggunakan Plotly.

#### Variabel Level Modul

| Nama | Nilai / Tipe | Kegunaan |
|---|---|---|
| `TREND_COLUMNS` | `list[str]` = `["periode", "pemasukan", "biaya", "laba_bersih"]` | Kolom wajib pada DataFrame masukan grafik |
| `CHART_COLORS` | `dict[str, str]` | Warna tiap seri: pemasukan hijau `#2E7D32`, biaya merah `#C62828`, laba bersih biru `#1565C0` |
| `CHART_LABELS` | `dict[str, str]` | Label legenda: `"Pemasukan"`, `"Biaya"`, `"Laba Bersih"` |

#### Fungsi `create_trend_chart(data: pd.DataFrame, title: str = "Tren Keuangan Untungin") -> go.Figure`

- **Parameter:**
  - `data`: DataFrame tren per periode.
  - `title`: judul grafik; nilai bawaan `"Tren Keuangan Untungin"`.
- **Variabel lokal:**
  - `missing`: list kolom dari `TREND_COLUMNS` yang tidak ditemukan di `data.columns`.
  - `figure`: objek `plotly.graph_objects.Figure`.
  - `column`: nama kolom seri saat iterasi.
- **Proses:**
  - Memeriksa kelengkapan kolom; jika ada yang kurang, melempar `ValueError`.
  - Membuat tiga trace `go.Scatter` dengan mode `lines+markers`: pemasukan, biaya, dan laba bersih.
  - Mengatur judul, label sumbu, hover, legenda, dan tema `plotly_white`.
- **Nilai kembali:** objek `go.Figure` yang siap ditampilkan dengan `st.plotly_chart()`.
- **Ketergantungan:** idealnya menerima DataFrame hasil `analytics.build_trend_dataframe()`, tetapi fungsi tersebut belum diimplementasikan.

---

### 1.5 `app.py`

File ini adalah antarmuka Streamlit. Saat ini fokusnya pada tata letak dan alur tampilan, belum pada penyimpanan data.

#### Konfigurasi Level Modul

Saat modul diimpor, `app.py` menjalankan:

```python
st.set_page_config(
    page_title="Untungin",
    layout="wide",
)
```

Konfigurasi ini harus dipanggil sebelum elemen Streamlit lain.

#### Fungsi `render_sidebar() -> tuple[str, str]`

- **Nilai kembali:** tuple `(business_type, period)`.
- **Variabel lokal:**
  - `business_type`: hasil `st.sidebar.selectbox` untuk memilih `"warung"` atau `"nelayan"`.
  - `period`: hasil `st.sidebar.radio` untuk memilih `"Harian"`, `"Mingguan"`, atau `"Bulanan"`.
- **Elemen tambahan:** `st.sidebar.caption()` untuk memberi catatan bahwa data contoh dan penyimpanan akan dihubungkan pada tahap berikutnya.

#### Fungsi `render_summary(period: str) -> None`

- **Parameter:**
  - `period`: periode aktif dari sidebar.
- **Variabel lokal:**
  - `col_pemasukan`, `col_biaya`, `col_laba`: tiga kolom dari `st.columns(3)`.
- **Kondisi saat ini:**
  - Menampilkan `st.metric` dengan nilai hardcoded `"Rp0"` untuk total pemasukan, total biaya, dan laba bersih.
  - Menampilkan `st.info()` bahwa kartu ringkasan masih placeholder.
- **TODO:** memakai `analytics.get_period_summary()` agar nilai dan status untung/rugi nyata.

#### Fungsi `render_transaction_form(business_type: str) -> None`

- **Parameter:**
  - `business_type`: jenis usaha aktif yang menentukan daftar kategori.
- **Variabel lokal:**
  - `col_tanggal`, `col_jenis`: dua kolom dari `st.columns(2)`.
  - `tx_date`: tanggal dari `st.date_input`, nilai bawaan `date.today()`.
  - `tx_type`: jenis transaksi dari `st.selectbox`.
  - `categories`: tuple kategori bawaan dari `get_default_categories(business_type, tx_type)`.
  - `category`: kategori yang dipilih dari `st.selectbox`.
  - `amount`: nominal dari `st.number_input`, minimal `0`, kelipatan `1000`.
  - `note`: catatan opsional dari `st.text_area`.
  - `submitted`: boolean dari `st.form_submit_button("Simpan Transaksi")`.
- **Kondisi saat ini:** jika `submitted` bernilai `True`, menampilkan `st.warning` bahwa penyimpanan belum diimplementasikan, lalu menampilkan ringkasan data yang akan disimpan.
- **TODO:** membuat objek `Transaction`, memanggil `validate()`, lalu menyimpan dengan `database.save_transaction()`.

#### Fungsi `render_chart_area(period: str) -> None`

- **Parameter:**
  - `period`: periode aktif untuk keterangan grafik.
- **Variabel lokal:** tidak ada.
- **Kondisi saat ini:** menampilkan subjudul, caption, dan `st.info("Area grafik masih placeholder.")`.
- **TODO:** memanggil `analytics.build_trend_dataframe()` lalu `charts.create_trend_chart()` dan menampilkannya dengan `st.plotly_chart()`.

#### Fungsi `main() -> None`

- **Variabel lokal:**
  - `business_type`, `period`: hasil `render_sidebar()`.
- **Proses:**
  - Menampilkan judul `"💰 Untungin"` dan caption aplikasi.
  - Memanggil `render_summary(period)`, `render_transaction_form(business_type)`, dan `render_chart_area(period)`.
  - Menampilkan footer bahwa beberapa fitur masih placeholder.
- **Nilai kembali:** tidak ada.

---

### 1.6 File Pendukung

#### `requirements.txt`

| Paket | Versi minimum | Kegunaan |
|---|---|---|
| `streamlit` | `>=1.40.0` | Antarmuka web aplikasi |
| `pandas` | `>=2.2.0` | Pengolahan dan agregasi data tabular |
| `plotly` | `>=5.24.0` | Grafik tren interaktif |

`sqlite3` tidak dicantumkan karena sudah termasuk pustaka standar Python.

#### `README.md`

README memuat:

- Latar belakang dan ide solusi Untungin.
- Fitur utama yang direncanakan.
- Tech stack: Streamlit, `sqlite3`, pandas, dan Plotly.
- Struktur proyek.
- Cara menjalankan aplikasi secara lokal.
- Pembagian peran tim.

README juga mencantumkan status bahwa proyek masih berupa kerangka awal. Beberapa fitur di README belum sepenuhnya ada di antarmuka, misalnya tombol tambah kategori kustom, kartu untung/rugi berwarna, dan grafik dari data nyata. Backend kategori kustom dan CRUD transaksi sudah tersedia di `database.py`.

---

## 2. Hubungan Antar-File & Alur Data

### 2.1 `models.py` ↔ `database.py`

- `models.py` mendefinisikan:
  - `BUSINESS_TYPES`, `TX_TYPE_INCOME`, `TX_TYPE_EXPENSE`, dan `DEFAULT_CATEGORIES`.
  - Kelas `Transaction` beserta metode `validate()` dan `to_dict()`.
- `database.py` memakai aturan yang sama pada skema SQL:
  - `CHECK (tx_type IN ('pemasukan', 'biaya'))`.
  - `CHECK (business_type IN ('warung', 'nelayan'))`.
  - `CHECK (amount > 0)`.
- `database.save_transaction()` memanggil `transaction.validate()` sebelum menyimpan, lalu menjalankan `INSERT` dan `commit()`.

### 2.2 `database.py` → `analytics.py`

Alur yang dirancang:

1. `database.get_transactions()` mengambil baris transaksi dari SQLite.
2. Hasilnya dikirim ke `analytics.transactions_to_dataframe(rows)`.
3. DataFrame yang terbentuk memiliki kolom `REQUIRED_COLUMNS`.
4. DataFrame diolah oleh:
   - `calculate_totals()` untuk total pemasukan, biaya, dan laba bersih.
   - `get_profit_status()` untuk status untung/rugi.
   - `filter_by_period()` dan `get_period_summary()` untuk ringkasan periode.
   - `build_trend_dataframe()` untuk data grafik.

**Kondisi saat ini:** `get_transactions()` sudah berjalan dan mengembalikan `list[dict]`, tetapi `build_trend_dataframe()` masih placeholder.

### 2.3 `analytics.py` → `charts.py`

- `analytics.TREND_COLUMNS` dan `charts.TREND_COLUMNS` sama-sama berisi:
  ```text
  ["periode", "pemasukan", "biaya", "laba_bersih"]
  ```
- `analytics.build_trend_dataframe()` direncanakan menghasilkan DataFrame dengan kolom tersebut.
- DataFrame itu menjadi masukan `charts.create_trend_chart(data, title)`.
- `create_trend_chart()` menghasilkan `plotly.graph_objects.Figure` yang siap ditampilkan.

**Kondisi saat ini:** `create_trend_chart()` sudah berfungsi dengan data sintetis, tetapi `build_trend_dataframe()` belum menghasilkan data nyata.

### 2.4 `app.py` sebagai Penghubung Antarmuka Streamlit

`app.py` mengimpor:

- `PERIODS` dari `analytics.py`.
- `BUSINESS_TYPES`, `BUSINESS_LABELS`, `TX_TYPES`, `TX_TYPE_LABELS`, dan `get_default_categories` dari `models.py`.

Alur yang dirancang di `app.py`:

1. Pengguna memilih jenis usaha dan periode di sidebar.
2. Form menampilkan kategori sesuai jenis usaha dan jenis transaksi.
3. Setelah tombol simpan ditekan, data dibentuk menjadi `Transaction`, divalidasi, lalu disimpan ke database.
4. `app.py` mengambil data, menghitung ringkasan dengan `analytics`, dan menampilkan kartu untung/rugi.
5. `app.py` menyiapkan data tren dengan `analytics.build_trend_dataframe()`, membuat grafik dengan `charts.create_trend_chart()`, lalu menampilkannya dengan `st.plotly_chart()`.

**Kondisi saat ini:** `app.py` belum mengimpor `database.py` maupun `charts.py`; ringkasan masih `Rp0`, submit form masih `st.warning`, dan area grafik masih `st.info`.

### 2.5 `requirements.txt` dan `README.md`

- `requirements.txt` memastikan dependensi eksternal yang dipakai kode tersedia: Streamlit, pandas, dan Plotly.
- `README.md` menjadi dokumentasi proyek: latar belakang, fitur, struktur, cara menjalankan, dan pembagian tugas.
- Dokumen ini melengkapi README dengan penjelasan teknis variabel dan alur data.

### 2.6 Diagram Alur Data yang Direncanakan

```text
                 ┌──────────────────────────────┐
                 │        app.py (Streamlit)     │
                 │  pilih usaha/periode, isi form│
                 └──────────────┬───────────────┘
                                │
                                ▼
                 ┌──────────────────────────────┐
                 │  models.Transaction           │
                 │  validate() → to_dict()       │
                 └──────────────┬───────────────┘
                                │
                                ▼
                 ┌──────────────────────────────┐
                 │        database.py            │
                 │  save_transaction()           │
                 │  get_transactions()           │
                 │  add_custom_category()        │
                 │  seed_example_data()          │
                 └──────────────┬───────────────┘
                                │ rows
                                ▼
                 ┌──────────────────────────────┐
                 │        analytics.py           │
                 │  transactions_to_dataframe()  │
                 │  calculate_totals()           │
                 │  get_period_summary()         │
                 │  build_trend_dataframe()      │
                 └──────────────┬───────────────┘
                                │ TREND_COLUMNS
                                ▼
                 ┌──────────────────────────────┐
                 │         charts.py             │
                 │  create_trend_chart()         │
                 │  → plotly Figure              │
                 └──────────────┬───────────────┘
                                │
                                ▼
                 ┌──────────────────────────────┐
                 │  app.py: st.plotly_chart()    │
                 └──────────────────────────────┘
```

### 2.7 Status Integrasi Saat Ini

```text
models.py        ✅ konstanta, Transaction, validate(), to_dict()
database.py      ✅ koneksi, skema, CRUD, kategori, dan seed data
analytics.py     ✅ total/periode/status; ❌ build_trend_dataframe()
charts.py        ✅ create_trend_chart(); butuh DataFrame tren
app.py           ⚠️ UI skeleton; ❌ integrasi database/analytics/charts
```

### 2.8 Catatan Konsistensi

- **`tx_type`:** `"pemasukan"` dan `"biaya"` konsisten di `models.py`, `database.py`, dan `analytics.py`.
- **`business_type`:** `"warung"` dan `"nelayan"` konsisten di `models.py` dan `database.py`.
- **Kolom DataFrame:** `REQUIRED_COLUMNS` di `analytics.py` sesuai dengan kolom tabel `transactions`, kecuali `id` dan `created_at` yang tidak dipakai untuk analisis.
- **Kolom tren:** `TREND_COLUMNS` di `analytics.py` dan `charts.py` sama.
- **Validasi UI vs model:** `app.py` memakai `min_value=0` pada input nominal, sedangkan `Transaction.validate()` mensyaratkan `amount > 0`. Ini perlu diselaraskan saat integrasi.
- **Periode mingguan:** dihitung Senin–Minggu. Pada hari Senin, periode mingguan hanya mencakup hari itu sampai Minggu berikutnya, bukan hari Minggu sebelumnya.
- **Fitur hapus:** `delete_transaction()` sudah tersedia di `database.py`, tetapi belum dihubungkan ke tombol di `app.py`.
- **Dokumentasi vs kode:** README menjelaskan fitur yang belum sepenuhnya diimplementasikan; gunakan status pada dokumen ini sebagai acuan teknis.

---

## 3. Ringkasan Cepat untuk Presentasi

1. **Input:** `app.py` menampilkan form; `models.Transaction` menyimpan struktur data dan aturan validasi.
2. **Penyimpanan:** `database.py` menyediakan koneksi, skema, CRUD transaksi, kategori kustom, dan seed data SQLite.
3. **Pengolahan:** `analytics.py` mengubah baris database menjadi DataFrame, menghitung total pemasukan/biaya/laba, dan menentukan status untung/rugi.
4. **Visualisasi:** `charts.py` membuat grafik Plotly dari DataFrame tren.
5. **Integrasi:** `app.py` akan menjadi penghubung seluruh modul; saat ini masih berupa kerangka dengan beberapa placeholder.
