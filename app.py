"""Aplikasi Streamlit Untungin — kerangka antarmuka awal.

Jalankan dengan:
    streamlit run app.py
"""

from __future__ import annotations

from datetime import date

import streamlit as st

from analytics import PERIODS
from models import (
    BUSINESS_LABELS,
    BUSINESS_TYPES,
    TX_TYPE_LABELS,
    TX_TYPES,
    get_default_categories,
)

# Konfigurasi halaman harus dipanggil sebelum elemen Streamlit lainnya.
st.set_page_config(
    page_title="Untungin",
    layout="wide",
)


def render_sidebar() -> tuple[str, str]:
    """Menampilkan pengaturan di sidebar.

    Output:
        Tuple ``(business_type, period)`` yang dipilih pengguna.
    """
    st.sidebar.header("Pengaturan")

    business_type = st.sidebar.selectbox(
        "Jenis usaha",
        options=list(BUSINESS_TYPES),
        format_func=lambda value: BUSINESS_LABELS[value],
    )
    period = st.sidebar.radio(
        "Periode ringkasan",
        options=list(PERIODS),
        horizontal=True,
    )

    st.sidebar.caption(
        "Data contoh dan penyimpanan permanen akan dihubungkan "
        "pada tahap berikutnya."
    )
    return business_type, period


def render_summary(period: str) -> None:
    """Menampilkan kartu ringkasan pemasukan, biaya, dan laba bersih.

    Parameter:
        period: Periode yang dipilih pengguna.

    Catatan:
        Nilai masih placeholder (Rp0) sampai data dari database dihubungkan.
    """
    st.subheader(f"Ringkasan {period}")

    col_pemasukan, col_biaya, col_laba = st.columns(3)
    col_pemasukan.metric("Total Pemasukan", "Rp0")
    col_biaya.metric("Total Biaya", "Rp0")
    col_laba.metric("Laba Bersih", "Rp0")

    # TODO: ganti placeholder di atas dengan hasil analytics.get_period_summary().
    st.info(
        "Kartu ringkasan masih placeholder. Hubungkan dengan data transaksi "
        "untuk melihat status untung/rugi."
    )


def render_transaction_form(business_type: str) -> None:
    """Menampilkan formulir pencatatan transaksi.

    Parameter:
        business_type: Jenis usaha yang dipilih, untuk menentukan kategori.
    """
    st.subheader("Catat Transaksi")

    with st.form("form_transaksi", clear_on_submit=True):
        col_tanggal, col_jenis = st.columns(2)

        tx_date = col_tanggal.date_input("Tanggal", value=date.today())
        tx_type = col_jenis.selectbox(
            "Jenis transaksi",
            options=list(TX_TYPES),
            format_func=lambda value: TX_TYPE_LABELS[value],
        )

        categories = get_default_categories(business_type, tx_type)
        category = st.selectbox("Kategori", options=list(categories))

        amount = st.number_input(
            "Nominal (Rp)",
            min_value=0,
            step=1000,
            help="Masukkan nominal tanpa titik atau koma, misalnya 150000.",
        )
        note = st.text_area(
            "Catatan (opsional)",
            placeholder="Contoh: jual beras 5 kg / bensin untuk melaut",
        )

        submitted = st.form_submit_button("Simpan Transaksi")

    if submitted:
        # TODO: buat objek Transaction, panggil validate(), lalu simpan ke database.
        st.warning(
            "Formulir sudah tampil, tetapi fungsi simpan ke database "
            "belum diimplementasikan."
        )
        st.caption(
            f"Data yang akan disimpan: {tx_date} · {TX_TYPE_LABELS[tx_type]} · "
            f"{category} · Rp{amount:,} · {BUSINESS_LABELS[business_type]}"
        )


def render_chart_area(period: str) -> None:
    """Menampilkan area grafik tren keuangan.

    Parameter:
        period: Periode yang dipilih pengguna.
    """
    st.subheader("Grafik Tren Keuangan")
    st.caption(
        f"Grafik pemasukan, biaya, dan laba bersih ({period.lower()}) "
        "akan tampil di area ini setelah data tersedia."
    )
    # TODO: panggil analytics.build_trend_dataframe() dan charts.create_trend_chart().
    st.info("Area grafik masih placeholder.")


def main() -> None:
    """Fungsi utama untuk merangkai seluruh tampilan aplikasi."""
    st.title("💰 Untungin")
    st.caption(
        "Pencatat keuangan harian untuk warung dan nelayan — "
        "hitung laba bersih otomatis, ketahui untung atau rugi."
    )

    business_type, period = render_sidebar()

    st.divider()
    render_summary(period)

    st.divider()
    render_transaction_form(business_type)

    st.divider()
    render_chart_area(period)

    st.divider()
    st.caption(
        "Kerangka awal proyek DDP 1 — beberapa fitur masih berupa placeholder."
    )


if __name__ == "__main__":
    main()
