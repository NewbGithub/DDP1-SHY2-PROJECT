"""Model data dan konstanta dasar untuk aplikasi Untungin.

Modul ini berisi:
- konstanta jenis usaha, jenis transaksi, dan kategori bawaan;
- kelas ``Transaction`` sebagai struktur satu catatan transaksi;
- validasi input dasar yang dapat dikembangkan pada tahap berikutnya.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import Optional

# ---------------------------------------------------------------------------
# Konstanta dasar
# ---------------------------------------------------------------------------

# Jenis usaha yang didukung. Nilai ini juga dipakai sebagai nilai di database.
BUSINESS_TYPES = ("warung", "nelayan")

# Label yang ditampilkan ke pengguna.
BUSINESS_LABELS = {
    "warung": "Warung",
    "nelayan": "Nelayan",
}

# Jenis transaksi: uang masuk dan uang keluar.
TX_TYPE_INCOME = "pemasukan"
TX_TYPE_EXPENSE = "biaya"
TX_TYPES = (TX_TYPE_INCOME, TX_TYPE_EXPENSE)
TX_TYPE_LABELS = {
    TX_TYPE_INCOME: "Pemasukan",
    TX_TYPE_EXPENSE: "Biaya",
}

# Kategori bawaan per jenis usaha dan jenis transaksi.
# Pengguna tetap boleh menambahkan kategori kustom melalui database.
DEFAULT_CATEGORIES: dict[str, dict[str, tuple[str, ...]]] = {
    "warung": {
        TX_TYPE_INCOME: ("Penjualan Barang",),
        TX_TYPE_EXPENSE: ("Belanja Stok", "Listrik", "Upah"),
    },
    "nelayan": {
        TX_TYPE_INCOME: ("Hasil Tangkapan",),
        TX_TYPE_EXPENSE: ("BBM", "Es Batu", "Perbaikan Alat Tangkap"),
    },
}


def get_default_categories(business_type: str, tx_type: str) -> tuple[str, ...]:
    """Mengembalikan kategori bawaan untuk jenis usaha dan jenis transaksi.

    Parameter:
        business_type: ``"warung"`` atau ``"nelayan"``.
        tx_type: ``"pemasukan"`` atau ``"biaya"``.

    Output:
        Tuple nama kategori. Tuple kosong jika kombinasi tidak dikenal.
    """
    return DEFAULT_CATEGORIES.get(business_type, {}).get(tx_type, ())


# ---------------------------------------------------------------------------
# Kelas transaksi
# ---------------------------------------------------------------------------

@dataclass
class Transaction:
    """Satu catatan transaksi keuangan.

    Atribut:
        date: Tanggal transaksi.
        tx_type: Jenis transaksi, yaitu ``"pemasukan"`` atau ``"biaya"``.
        category: Nama kategori, misalnya ``"Penjualan Barang"``.
        amount: Nominal transaksi dalam rupiah (bilangan bulat positif).
        business_type: Jenis usaha, yaitu ``"warung"`` atau ``"nelayan"``.
        note: Catatan tambahan (opsional).
        id: ID database; ``None`` sebelum transaksi disimpan.
    """

    date: date
    tx_type: str
    category: str
    amount: int
    business_type: str
    note: str = ""
    id: Optional[int] = None

    def validate(self) -> None:
        """Melakukan validasi dasar sebelum transaksi disimpan.

        Output:
            Tidak mengembalikan nilai.

        Raises:
            ValueError: Jika ada data yang tidak valid.
        """
        if self.business_type not in BUSINESS_TYPES:
            raise ValueError(
                f"Jenis usaha tidak dikenal: {self.business_type!r}. "
                f"Pilihan: {BUSINESS_TYPES}"
            )

        if self.tx_type not in TX_TYPES:
            raise ValueError(
                f"Jenis transaksi tidak dikenal: {self.tx_type!r}. "
                f"Pilihan: {TX_TYPES}"
            )

        if not self.category or not self.category.strip():
            raise ValueError("Kategori tidak boleh kosong.")

        if self.amount <= 0:
            raise ValueError("Nominal transaksi harus lebih dari 0.")

        # TODO: tambahkan aturan validasi lain bila diperlukan,
        # misalnya menolak tanggal di masa depan atau nominal maksimum.

    def to_dict(self) -> dict[str, object]:
        """Mengubah transaksi menjadi dictionary yang siap disimpan.

        Output:
            Dictionary dengan tanggal dalam format ISO (YYYY-MM-DD).
        """
        return {
            "id": self.id,
            "date": self.date.isoformat(),
            "tx_type": self.tx_type,
            "category": self.category,
            "amount": self.amount,
            "note": self.note,
            "business_type": self.business_type,
        }
