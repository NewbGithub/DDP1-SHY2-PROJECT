"""Pengelolaan basis data SQLite untuk aplikasi Untungin.

Modul ini menyediakan koneksi, inisialisasi skema, operasi CRUD transaksi,
pengelolaan kategori kustom, dan pengisian data contoh.
"""

from __future__ import annotations

import sqlite3
from datetime import date, timedelta
from pathlib import Path
from typing import Optional

from models import (
    BUSINESS_TYPES,
    DEFAULT_CATEGORIES,
    TX_TYPE_EXPENSE,
    TX_TYPE_INCOME,
    TX_TYPES,
    Transaction,
)

# Nama berkas database utama (dipertahankan untuk kompatibilitas).
DB_NAME = "untungin.db"

# Lokasi absolut agar konsisten walau aplikasi dijalankan dari folder lain.
FOLDER_PROYEK = Path(__file__).resolve().parent
DB_PATH = FOLDER_PROYEK / DB_NAME
DEMO_DB_PATH = FOLDER_PROYEK / "untungin_demo.db"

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


def get_connection(db_path: str | Path = DB_PATH) -> sqlite3.Connection:
    """Membuka koneksi ke database SQLite.

    Parameter:
        db_path: Lokasi file database. Default ``DB_PATH`` (``untungin.db``) di
            folder proyek. Bisa diisi ``DEMO_DB_PATH`` untuk mode demo atau
            ``":memory:"`` untuk pengujian.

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
    """
    transaction.validate()

    cursor = connection.execute(
        """
        INSERT INTO transactions
            (date, tx_type, category, amount, note, business_type)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            transaction.date.isoformat(),
            transaction.tx_type,
            transaction.category,
            transaction.amount,
            transaction.note,
            transaction.business_type,
        ),
    )
    connection.commit()

    return int(cursor.lastrowid)


def get_transactions(
    connection: sqlite3.Connection,
    business_type: Optional[str] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
) -> list[dict]:
    """Mengambil daftar transaksi dengan filter opsional.

    Parameter:
        connection: Koneksi SQLite.
        business_type: Filter jenis usaha (``"warung"``/``"nelayan"``).
        start_date: Tanggal awal format ``YYYY-MM-DD`` (opsional).
        end_date: Tanggal akhir format ``YYYY-MM-DD`` (opsional).

    Output:
        List dictionary transaksi, diurutkan dari tanggal dan ID terbaru.
    """
    query = """
        SELECT id, date, tx_type, category, amount, note, business_type, created_at
        FROM transactions
    """
    conditions: list[str] = []
    params: list[object] = []

    if business_type is not None:
        conditions.append("business_type = ?")
        params.append(business_type)

    if start_date is not None:
        conditions.append("date >= ?")
        params.append(start_date)

    if end_date is not None:
        conditions.append("date <= ?")
        params.append(end_date)

    if conditions:
        query += " WHERE " + " AND ".join(conditions)

    query += " ORDER BY date DESC, id DESC"

    cursor = connection.execute(query, params)
    columns = [column[0] for column in cursor.description]
    return [dict(zip(columns, row)) for row in cursor.fetchall()]


def update_transaction(
    connection: sqlite3.Connection,
    transaction_id: int,
    transaction: Transaction,
) -> bool:
    """Memperbarui satu transaksi yang sudah ada berdasarkan ID.

    Parameter:
        connection: Koneksi SQLite.
        transaction_id: ID transaksi yang akan diperbarui.
        transaction: Objek ``Transaction`` berisi nilai baru. Validasi yang
            sama dengan :func:`save_transaction` tetap dijalankan.

    Output:
        ``True`` jika ada baris yang diperbarui, ``False`` jika ID tidak
        ditemukan.

    Raises:
        ValueError: Jika data transaksi baru tidak valid.
    """
    transaction.validate()

    cursor = connection.execute(
        """
        UPDATE transactions
        SET date = ?, tx_type = ?, category = ?, amount = ?, note = ?,
            business_type = ?
        WHERE id = ?
        """,
        (
            transaction.date.isoformat(),
            transaction.tx_type,
            transaction.category,
            transaction.amount,
            transaction.note,
            transaction.business_type,
            transaction_id,
        ),
    )
    connection.commit()

    return cursor.rowcount > 0


def delete_transaction(connection: sqlite3.Connection, transaction_id: int) -> bool:
    """Menghapus satu transaksi berdasarkan ID.

    Parameter:
        connection: Koneksi SQLite.
        transaction_id: ID transaksi yang akan dihapus.

    Output:
        ``True`` jika ada baris yang terhapus, ``False`` jika ID tidak ditemukan.
    """
    cursor = connection.execute(
        "DELETE FROM transactions WHERE id = ?",
        (transaction_id,),
    )
    connection.commit()

    return cursor.rowcount > 0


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

    Raises:
        ValueError: Jika jenis usaha, jenis transaksi, atau nama tidak valid,
            atau jika kategori sudah ada.
    """
    if business_type not in BUSINESS_TYPES:
        raise ValueError(
            f"Jenis usaha tidak dikenal: {business_type!r}. "
            f"Pilihan: {BUSINESS_TYPES}"
        )

    if tx_type not in TX_TYPES:
        raise ValueError(
            f"Jenis transaksi tidak dikenal: {tx_type!r}. "
            f"Pilihan: {TX_TYPES}"
        )

    clean_name = name.strip() if isinstance(name, str) else ""
    if not clean_name:
        raise ValueError("Nama kategori tidak boleh kosong.")

    try:
        cursor = connection.execute(
            """
            INSERT INTO categories (business_type, tx_type, name, is_default)
            VALUES (?, ?, ?, 0)
            """,
            (business_type, tx_type, clean_name),
        )
        connection.commit()
    except sqlite3.IntegrityError as exc:
        connection.rollback()
        raise ValueError(
            f"Kategori '{clean_name}' sudah ada untuk usaha '{business_type}' "
            f"dan jenis transaksi '{tx_type}'."
        ) from exc

    return int(cursor.lastrowid)


def get_categories(
    connection: sqlite3.Connection,
    business_type: str,
    tx_type: Optional[str] = None,
) -> list[str]:
    """Mengambil nama kategori bawaan dan kustom tanpa duplikat.

    Parameter:
        connection: Koneksi SQLite.
        business_type: Jenis usaha yang ingin diambil kategorinya.
        tx_type: Filter jenis transaksi (opsional).

    Output:
        List nama kategori. Kategori bawaan diambil dari
        ``models.DEFAULT_CATEGORIES``, lalu digabung dengan kategori kustom
        dari tabel ``categories``.
    """
    if business_type not in BUSINESS_TYPES:
        raise ValueError(
            f"Jenis usaha tidak dikenal: {business_type!r}. "
            f"Pilihan: {BUSINESS_TYPES}"
        )

    if tx_type is not None and tx_type not in TX_TYPES:
        raise ValueError(
            f"Jenis transaksi tidak dikenal: {tx_type!r}. "
            f"Pilihan: {TX_TYPES}"
        )

    jenis_transaksi = (tx_type,) if tx_type is not None else TX_TYPES

    default_categories: list[str] = []
    for jenis in jenis_transaksi:
        default_categories.extend(
            DEFAULT_CATEGORIES.get(business_type, {}).get(jenis, ())
        )

    query = "SELECT name FROM categories WHERE business_type = ?"
    params: list[object] = [business_type]

    if tx_type is not None:
        query += " AND tx_type = ?"
        params.append(tx_type)

    query += " ORDER BY name"

    custom_categories = [
        row[0] for row in connection.execute(query, params).fetchall()
    ]

    hasil: list[str] = []
    sudah_ada: set[str] = set()

    for kategori in [*default_categories, *custom_categories]:
        if kategori not in sudah_ada:
            sudah_ada.add(kategori)
            hasil.append(kategori)

    return hasil


def seed_example_data(connection: sqlite3.Connection) -> int:
    """Mengisi database dengan transaksi contoh yang idempoten.

    Data mencakup warung dan nelayan selama beberapa hari terakhir,
    termasuk hari ini. Ada hari yang untung dan hari yang rugi meskipun
    omzetnya besar.

    Parameter:
        connection: Koneksi SQLite yang sudah diinisialisasi.

    Output:
        Jumlah transaksi contoh yang berhasil dimasukkan. Mengembalikan ``0``
        jika tabel ``transactions`` sudah berisi data.
    """
    jumlah_awal = connection.execute(
        "SELECT COUNT(*) FROM transactions"
    ).fetchone()[0]

    if jumlah_awal > 0:
        return 0

    hari_ini = date.today()

    # (offset_hari, business_type, tx_type, category, amount, note)
    contoh_data = [
        # Warung: hari ini untung.
        (0, "warung", TX_TYPE_INCOME, "Penjualan Barang", 450_000, "Penjualan harian warung"),
        (0, "warung", TX_TYPE_EXPENSE, "Belanja Stok", 120_000, "Stok minuman dan sembako"),
        (0, "warung", TX_TYPE_EXPENSE, "Listrik", 30_000, "Listrik warung"),

        # Warung: omzet besar, tetapi rugi karena belanja stok dan upah.
        (1, "warung", TX_TYPE_INCOME, "Penjualan Barang", 900_000, "Omzet besar karena banyak pembeli"),
        (1, "warung", TX_TYPE_EXPENSE, "Belanja Stok", 750_000, "Restock besar"),
        (1, "warung", TX_TYPE_EXPENSE, "Upah", 200_000, "Upah bantu jaga warung"),

        # Warung: hari yang untung.
        (2, "warung", TX_TYPE_INCOME, "Penjualan Barang", 350_000, "Penjualan harian warung"),
        (2, "warung", TX_TYPE_EXPENSE, "Belanja Stok", 100_000, "Stok harian"),

        # Warung: omzet cukup besar, tetapi rugi karena stok mahal.
        (3, "warung", TX_TYPE_INCOME, "Penjualan Barang", 800_000, "Penjualan ramai"),
        (3, "warung", TX_TYPE_EXPENSE, "Belanja Stok", 850_000, "Stok harga naik"),

        # Nelayan: hari ini untung.
        (0, "nelayan", TX_TYPE_INCOME, "Hasil Tangkapan", 1_200_000, "Hasil tangkapan hari ini"),
        (0, "nelayan", TX_TYPE_EXPENSE, "BBM", 300_000, "Bensin untuk melaut"),
        (0, "nelayan", TX_TYPE_EXPENSE, "Es Batu", 50_000, "Es untuk menyimpan ikan"),

        # Nelayan: omzet besar, tetapi rugi karena BBM dan perbaikan alat.
        (1, "nelayan", TX_TYPE_INCOME, "Hasil Tangkapan", 1_200_000, "Tangkapan banyak"),
        (1, "nelayan", TX_TYPE_EXPENSE, "BBM", 900_000, "BBM untuk trip jauh"),
        (1, "nelayan", TX_TYPE_EXPENSE, "Perbaikan Alat Tangkap", 350_000, "Perbaikan jaring"),
        (1, "nelayan", TX_TYPE_EXPENSE, "Es Batu", 50_000, "Es untuk hasil tangkapan"),

        # Nelayan: hari yang untung.
        (2, "nelayan", TX_TYPE_INCOME, "Hasil Tangkapan", 900_000, "Hasil tangkapan harian"),
        (2, "nelayan", TX_TYPE_EXPENSE, "BBM", 250_000, "BBM melaut"),
        (2, "nelayan", TX_TYPE_EXPENSE, "Es Batu", 50_000, "Es batu"),

        # Nelayan: omzet besar, tetapi rugi karena biaya operasional tinggi.
        (3, "nelayan", TX_TYPE_INCOME, "Hasil Tangkapan", 1_400_000, "Tangkapan melimpah"),
        (3, "nelayan", TX_TYPE_EXPENSE, "BBM", 1_200_000, "BBM trip panjang"),
        (3, "nelayan", TX_TYPE_EXPENSE, "Perbaikan Alat Tangkap", 300_000, "Perbaikan mesin tempel"),
        (3, "nelayan", TX_TYPE_EXPENSE, "Es Batu", 50_000, "Es batu"),
    ]

    contoh_transaksi = [
        Transaction(
            date=hari_ini - timedelta(days=offset),
            tx_type=tx_type,
            category=category,
            amount=amount,
            business_type=business_type,
            note=note,
        )
        for offset, business_type, tx_type, category, amount, note in contoh_data
    ]

    # Validasi semua data terlebih dahulu agar tidak ada data setengah jadi
    # akibat kesalahan validasi di tengah proses.
    for transaksi in contoh_transaksi:
        transaksi.validate()

    for transaksi in contoh_transaksi:
        save_transaction(connection, transaksi)

    return len(contoh_transaksi)
