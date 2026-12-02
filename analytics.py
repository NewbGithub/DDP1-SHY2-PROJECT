"""Fungsi analisis data transaksi menggunakan pandas.

Alur umum:
1. Ambil data dari database (``database.get_transactions``).
2. Ubah menjadi DataFrame dengan ``transactions_to_dataframe``.
3. Hitung ringkasan periode dengan ``get_period_summary``.
4. Siapkan data tren dengan ``build_trend_dataframe`` untuk grafik.
"""

from __future__ import annotations

import calendar
from datetime import date, timedelta
from typing import Optional

import pandas as pd

from models import TX_TYPE_EXPENSE, TX_TYPE_INCOME

PERIOD_DAILY = "Harian"
PERIOD_WEEKLY = "Mingguan"
PERIOD_MONTHLY = "Bulanan"
PERIODS = (PERIOD_DAILY, PERIOD_WEEKLY, PERIOD_MONTHLY)

REQUIRED_COLUMNS = ["date", "tx_type", "category", "amount", "note", "business_type"]
TREND_COLUMNS = ["periode", "pemasukan", "biaya", "laba_bersih"]


def transactions_to_dataframe(rows: list[object]) -> pd.DataFrame:
    """Mengubah hasil query database menjadi DataFrame siap analisis.

    Parameter:
        rows: List ``sqlite3.Row`` atau dictionary transaksi.

    Output:
        DataFrame dengan kolom ``REQUIRED_COLUMNS``. Kolom ``date``
        bertipe datetime dan ``amount`` bertipe integer.
    """
    if not rows:
        return pd.DataFrame(columns=REQUIRED_COLUMNS)

    data = pd.DataFrame([dict(row) for row in rows])

    # Pastikan semua kolom yang dibutuhkan tersedia.
    for column in REQUIRED_COLUMNS:
        if column not in data.columns:
            data[column] = None

    data["date"] = pd.to_datetime(data["date"], errors="coerce")
    data["amount"] = pd.to_numeric(data["amount"], errors="coerce").fillna(0).astype(int)
    return data[REQUIRED_COLUMNS]


def calculate_totals(data: pd.DataFrame) -> dict[str, int]:
    """Menghitung total pemasukan, total biaya, dan laba bersih.

    Parameter:
        data: DataFrame transaksi (minimal kolom ``tx_type`` dan ``amount``).

    Output:
        Dictionary:
        ``{"total_pemasukan": int, "total_biaya": int, "laba_bersih": int}``.
        ``laba_bersih = total_pemasukan - total_biaya``.
    """
    if data.empty:
        return {"total_pemasukan": 0, "total_biaya": 0, "laba_bersih": 0}

    total_pemasukan = int(
        data.loc[data["tx_type"] == TX_TYPE_INCOME, "amount"].sum()
    )
    total_biaya = int(
        data.loc[data["tx_type"] == TX_TYPE_EXPENSE, "amount"].sum()
    )
    laba_bersih = total_pemasukan - total_biaya
    return {
        "total_pemasukan": total_pemasukan,
        "total_biaya": total_biaya,
        "laba_bersih": laba_bersih,
    }


def get_profit_status(laba_bersih: int) -> tuple[str, str]:
    """Menentukan status untung/rugi dari laba bersih.

    Parameter:
        laba_bersih: Hasil ``total_pemasukan - total_biaya``.

    Output:
        Tuple ``(label, warna)``, misalnya ``("Untung", "green")``.
    """
    if laba_bersih > 0:
        return "Untung", "green"
    if laba_bersih < 0:
        return "Rugi", "red"
    return "Impas", "gray"


def get_period_range(
    period: str,
    reference_date: Optional[date] = None,
) -> tuple[date, date]:
    """Menghitung tanggal awal dan akhir untuk periode yang dipilih.

    Parameter:
        period: ``"Harian"``, ``"Mingguan"``, atau ``"Bulanan"``.
        reference_date: Tanggal acuan. Default hari ini.

    Output:
        Tuple ``(tanggal_awal, tanggal_akhir)`` inklusif.

    Raises:
        ValueError: Jika ``period`` tidak dikenal.
    """
    reference = reference_date or date.today()

    if period == PERIOD_DAILY:
        return reference, reference

    if period == PERIOD_WEEKLY:
        # Minggu dimulai hari Senin dan berakhir hari Minggu.
        start = reference - timedelta(days=reference.weekday())
        end = start + timedelta(days=6)
        return start, end

    if period == PERIOD_MONTHLY:
        start = reference.replace(day=1)
        last_day = calendar.monthrange(reference.year, reference.month)[1]
        end = reference.replace(day=last_day)
        return start, end

    raise ValueError(f"Periode tidak dikenal: {period!r}. Pilihan: {PERIODS}")


def filter_by_period(
    data: pd.DataFrame,
    period: str,
    reference_date: Optional[date] = None,
) -> pd.DataFrame:
    """Menyaring transaksi sesuai periode.

    Parameter:
        data: DataFrame transaksi dengan kolom ``date`` bertipe datetime.
        period: ``"Harian"``, ``"Mingguan"``, atau ``"Bulanan"``.
        reference_date: Tanggal acuan. Default hari ini.

    Output:
        Salinan DataFrame yang hanya berisi transaksi dalam periode tersebut.
    """
    if data.empty:
        return data.copy()

    start, end = get_period_range(period, reference_date)
    start_ts = pd.Timestamp(start)
    end_ts = pd.Timestamp(end) + pd.Timedelta(days=1)  # akhir hari inklusif

    tanggal = pd.to_datetime(data["date"], errors="coerce")
    mask = (tanggal >= start_ts) & (tanggal < end_ts)
    return data.loc[mask].copy()


def get_period_summary(
    data: pd.DataFrame,
    period: str,
    reference_date: Optional[date] = None,
) -> dict[str, object]:
    """Membuat ringkasan keuangan untuk satu periode.

    Parameter:
        data: DataFrame transaksi.
        period: ``"Harian"``, ``"Mingguan"``, atau ``"Bulanan"``.
        reference_date: Tanggal acuan. Default hari ini.

    Output:
        Dictionary berisi total pemasukan, total biaya, laba bersih,
        status, warna, dan rentang tanggal periode.
    """
    filtered = filter_by_period(data, period, reference_date)
    totals = calculate_totals(filtered)
    status, color = get_profit_status(totals["laba_bersih"])
    start, end = get_period_range(period, reference_date)

    return {
        **totals,
        "status": status,
        "warna": color,
        "periode": period,
        "tanggal_awal": start.isoformat(),
        "tanggal_akhir": end.isoformat(),
    }


def build_trend_dataframe(
    data: pd.DataFrame,
    period: str,
) -> pd.DataFrame:
    """Menyiapkan data agregat untuk grafik tren.

    Parameter:
        data: DataFrame transaksi dengan kolom ``date``, ``tx_type``, ``amount``.
        period: ``"Harian"``, ``"Mingguan"``, atau ``"Bulanan"``.

    Output:
        DataFrame dengan kolom ``TREND_COLUMNS``:
        ``periode``, ``pemasukan``, ``biaya``, ``laba_bersih``.
    """
    if period not in PERIODS:
        raise ValueError(f"Periode tidak valid: {period}")
    if data.empty:
        return pd.DataFrame(columns=TREND_COLUMNS)

    trend = data.copy()

    trend["date"] = pd.to_datetime(trend["date"], errors="coerce")
    trend = trend.dropna(subset=["date"])

    if trend.empty:
        return pd.DataFrame(columns=TREND_COLUMNS)

    if period == PERIOD_DAILY:
        trend["periode"] = trend["date"].dt.strftime("%Y-%m-%d")

    elif period == PERIOD_WEEKLY:
        trend["periode"] = (
            trend["date"]
            - pd.to_timedelta(trend["date"].dt.weekday, unit="D")
        ).dt.strftime("%Y-%m-%d")

    else:
        trend["periode"] = trend["date"].dt.strftime("%Y-%m")

    trend["pemasukan"] = trend["amount"].where(
        trend["tx_type"] == TX_TYPE_INCOME, 0
    )

    trend["biaya"] = trend["amount"].where(
        trend["tx_type"] == TX_TYPE_EXPENSE, 0
    )

    result = (
        trend.groupby("periode")[["pemasukan", "biaya"]]
        .sum()
        .reset_index()
    )

    result["laba_bersih"] = (
        result["pemasukan"] - result["biaya"]
    )

    result = result.sort_values("periode").reset_index(drop=True)

    return result[TREND_COLUMNS]