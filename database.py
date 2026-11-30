"""Pengelolaan basis data SQLite untuk aplikasi Untungin.

Fungsi di modul ini masih berupa kerangka. Bagian yang bertanda TODO
perlu diisi pada tahap implementasi berikutnya.
"""

from __future__ import annotations

import sqlite3
from typing import Optional

from models import Transaction

DB_NAME = "untungin.db"

SCHEMA_TRANSACTIONS = """
CREATE TABLE IF NOT EXISTS transactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date TEXT NOT NULL,
    tx_type TEXT NOT NULL CHECK (tx_type IN ('pemasukan', 'biaya')),
    category TEXT NOT NULL,
    amount INTEGER NOT NULL CHECK (amount > 0),
    note TEXT NOT NULL DEFAULT '',
    business_type TEXT NOT NULL CHECK (business_type IN ('warung', 'nelayan')),
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
"""

SCHEMA_CATEGORIES = """
CREATE TABLE IF NOT EXISTS categories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    business_type TEXT NOT NULL CHECK (business_type IN ('warung', 'nelayan')),
    tx_type TEXT NOT NULL CHECK (tx_type IN ('pemasukan', 'biaya')),
    name TEXT NOT NULL,
    is_default INTEGER NOT NULL DEFAULT 0 CHECK (is_default IN (0, 1)),
    UNIQUE (business_type, tx_type, name)
);
"""

SCHEMA_INDEXES = """
CREATE INDEX IF NOT EXISTS idx_transactions_date
    ON transactions (date);

CREATE INDEX IF NOT EXISTS idx_transactions_business_type
    ON transactions (business_type);
"""


def get_connection(db_path: str = DB_NAME) -> sqlite3.Connection:
    """Membuka koneksi ke database SQLite.

    Parameter:
        db_path: Lokasi file database. Default ``untungin.db`` di folder proyek.

    Output:
        Objek ``sqlite3.Connection`` dengan ``row_factory`` berupa ``sqlite3.Row``.
    """
    connection = sqlite3.connect(db_path)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON;")
    return connection


def init_db(connection: sqlite3.Connection) -> None:
    """Membuat tabel dan indeks dasar jika belum ada.

    Parameter:
        connection: Koneksi SQLite yang sudah dibuka.

    Output:
        Tidak mengembalikan nilai.
    """
    with connection:
        connection.execute(SCHEMA_TRANSACTIONS)
        connection.execute(SCHEMA_CATEGORIES)
        connection.executescript(SCHEMA_INDEXES)


def save_transaction(connection: sqlite3.Connection, transaction: Transaction) -> int:
    """Menyimpan satu transaksi ke tabel ``transactions``.

    Parameter:
        connection: Koneksi SQLite yang sudah dibuka.
        transaction: Objek ``Transaction`` yang akan disimpan.

    Output:
        ID baris baru di database.

    TODO:
        - Jalankan ``INSERT INTO transactions (...) VALUES (...)``.
        - Kembalikan ``cursor.lastrowid``.
    """
    transaction.validate()
    raise NotImplementedError("save_transaction belum diimplementasikan.")


def get_transactions(
    connection: sqlite3.Connection,
    business_type: Optional[str] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
) -> list[sqlite3.Row]:
    """Mengambil daftar transaksi dengan filter opsional.

    Parameter:
        connection: Koneksi SQLite.
        business_type: Filter jenis usaha (``"warung"``/``"nelayan"``).
        start_date: Tanggal awal format ``YYYY-MM-DD`` (opsional).
        end_date: Tanggal akhir format ``YYYY-MM-DD`` (opsional).

    Output:
        List baris transaksi (``sqlite3.Row``), diurutkan dari tanggal terbaru.

    TODO:
        - Susun kueri ``SELECT`` dengan klausa ``WHERE`` sesuai filter.
        - Gunakan parameter ``?`` agar aman dari SQL injection.
    """
    raise NotImplementedError("get_transactions belum diimplementasikan.")


def add_custom_category(
    connection: sqlite3.Connection,
    business_type: str,
    tx_type: str,
    name: str,
) -> int:
    """Menambahkan kategori kustom ke tabel ``categories``.

    Parameter:
        connection: Koneksi SQLite.
        business_type: Jenis usaha pemilik kategori.
        tx_type: Jenis transaksi kategori.
        name: Nama kategori baru.

    Output:
        ID kategori baru.

    TODO:
        - Validasi ``business_type``, ``tx_type``, dan ``name``.
        - Tangani kategori duplikat (``UNIQUE``).
    """
    raise NotImplementedError("add_custom_category belum diimplementasikan.")


def get_categories(
    connection: sqlite3.Connection,
    business_type: str,
    tx_type: Optional[str] = None,
) -> list[str]:
    """Mengambil nama kategori dari database.

    Parameter:
        connection: Koneksi SQLite.
        business_type: Jenis usaha yang ingin diambil kategorinya.
        tx_type: Filter jenis transaksi (opsional).

    Output:
        List nama kategori. Kategori bawaan dan kustom dapat digabung
        pada tahap implementasi.
    """
    raise NotImplementedError("get_categories belum diimplementasikan.")


def seed_example_data(connection: sqlite3.Connection) -> None:
    """Mengisi database dengan beberapa transaksi contoh.

    Parameter:
        connection: Koneksi SQLite yang sudah diinisialisasi.

    Output:
        Tidak mengembalikan nilai.

    TODO:
        - Buat 5-10 transaksi contoh untuk warung dan nelayan.
        - Pastikan fungsi ini hanya dijalankan saat database masih kosong.
        - Gunakan ``save_transaction`` agar validasi tetap berjalan.
    """
    raise NotImplementedError("seed_example_data belum diimplementasikan.")
