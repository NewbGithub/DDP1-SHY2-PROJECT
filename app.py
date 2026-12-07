"""Antarmuka web Untungin (Streamlit).

File ini hanya mengatur TAMPILAN. Semua data dan perhitungan dipanggil dari
modul teman satu kelompok:

- ``database.py``  -> simpan/ambil transaksi dan kategori (sqlite3)
- ``analytics.py`` -> ringkasan untung/rugi dan data tren (pandas)
- ``charts.py``    -> grafik tren (Plotly)
- ``models.py``    -> konstanta jenis usaha, jenis transaksi, dan ``Transaction``

Cara menjalankan:  streamlit run app.py
"""

from __future__ import annotations

from contextlib import closing
from datetime import date, timedelta

import pandas as pd
import streamlit as st

import analytics
import charts
import database
from models import (
    BUSINESS_LABELS,
    BUSINESS_TYPES,
    TX_TYPE_EXPENSE,
    TX_TYPE_LABELS,
    TX_TYPES,
    TX_TYPE_INCOME,
    Transaction,
)

# ---------------------------------------------------------------------------
# Palet warna (sama dengan .streamlit/config.toml dan desain Figma)
# ---------------------------------------------------------------------------
WARNA_DAUN = "#96AE5A"
WARNA_LANGIT = "#AEC8E2"
WARNA_COKELAT = "#5A3626"
WARNA_KARTU = "#FBF8F0"
WARNA_TEKS = "#4A2C1E"
WARNA_GARIS = "#DDD5BF"

# ---------------------------------------------------------------------------
# Teks bahasa sehari-hari
# ---------------------------------------------------------------------------
NAMA_HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
NAMA_BULAN = [
    "Januari", "Februari", "Maret", "April", "Mei", "Juni",
    "Juli", "Agustus", "September", "Oktober", "November", "Desember",
]
FRASA_PERIODE = {  # dipakai di awal kalimat, mis. "Hari ini untung ..."
    analytics.PERIOD_DAILY: "Hari ini",
    analytics.PERIOD_WEEKLY: "Minggu ini",
    analytics.PERIOD_MONTHLY: "Bulan ini",
}
FRASA_JUDUL = {  # dipakai di tengah kalimat, mis. "Untung atau rugi hari ini?"
    analytics.PERIOD_DAILY: "hari ini",
    analytics.PERIOD_WEEKLY: "minggu ini",
    analytics.PERIOD_MONTHLY: "bulan ini",
}
FRASA_PEMBANDING = {
    analytics.PERIOD_DAILY: "kemarin",
    analytics.PERIOD_WEEKLY: "minggu lalu",
    analytics.PERIOD_MONTHLY: "bulan lalu",
}

CSS = f"""
<style>
.banner {{
    padding: 24px 28px; border-radius: 14px; border: 1px solid;
    margin-bottom: 16px;
}}
.banner h1 {{ margin: 0; padding: 0; font-size: 2.2rem; line-height: 1.2; }}
.banner p {{ margin: 6px 0 0 0; font-size: 1.05rem; color: {WARNA_TEKS}; }}
.banner.untung {{ background: #E4ECCB; border-color: {WARNA_DAUN}; }}
.banner.untung h1 {{ color: #5E7A2A; }}
.banner.rugi {{ background: #F6DDD5; border-color: #C0503A; }}
.banner.rugi h1 {{ color: #C0503A; }}
.banner.impas {{ background: {WARNA_KARTU}; border-color: {WARNA_GARIS}; }}
.banner.impas h1 {{ color: {WARNA_TEKS}; }}
[data-testid="stMetric"] {{
    background: {WARNA_KARTU}; border: 1px solid {WARNA_GARIS};
    border-radius: 14px; padding: 16px;
}}
</style>
"""


# ---------------------------------------------------------------------------
# Fungsi bantu tampilan
# ---------------------------------------------------------------------------
def format_rupiah(nilai: int) -> str:
    """Contoh: 150000 -> 'Rp150.000', -80000 -> '-Rp80.000'."""
    teks = f"{abs(int(nilai)):,}".replace(",", ".")
    return f"-Rp{teks}" if nilai < 0 else f"Rp{teks}"


def format_tanggal(tanggal: date) -> str:
    """Contoh: 'Kamis, 26 November 2026'."""
    return (
        f"{NAMA_HARI[tanggal.weekday()]}, {tanggal.day} "
        f"{NAMA_BULAN[tanggal.month - 1]} {tanggal.year}"
    )


def tanggal_pembanding(periode: str, hari_ini: date) -> date:
    """Tanggal acuan periode sebelumnya (untuk panah naik/turun di kartu)."""
    if periode == analytics.PERIOD_DAILY:
        return hari_ini - timedelta(days=1)
    if periode == analytics.PERIOD_WEEKLY:
        return hari_ini - timedelta(days=7)
    return hari_ini.replace(day=1) - timedelta(days=1)


def teks_selisih(sekarang: int, sebelumnya: int):
    """Teks delta untuk st.metric. None jika tidak ada perubahan."""
    selisih = sekarang - sebelumnya
    return None if selisih == 0 else format_rupiah(selisih)


def terapkan_tema_grafik(figure) -> None:
    """Mewarnai grafik dari charts.py supaya sesuai palet Untungin."""
    warna = {"Pemasukan": WARNA_DAUN, "Biaya": WARNA_LANGIT, "Laba Bersih": WARNA_COKELAT}
    for trace in figure.data:
        if trace.name in warna:
            trace.update(
                line={"color": warna[trace.name], "width": 3},
                marker={"color": warna[trace.name], "size": 7},
            )
    figure.update_layout(
        paper_bgcolor=WARNA_KARTU,
        plot_bgcolor=WARNA_KARTU,
        font={"family": "Frank Ruhl Libre, serif", "color": WARNA_TEKS},
        margin={"l": 10, "r": 10, "t": 50, "b": 10},
    )
    figure.update_xaxes(gridcolor=WARNA_GARIS)
    figure.update_yaxes(gridcolor=WARNA_GARIS)


@st.cache_resource
def siapkan_database() -> bool:
    """Menyiapkan database utama (kosong) dan database demo (terisi contoh)."""
    # Database utama: hanya skema, tanpa data contoh.
    with closing(database.get_connection(database.DB_PATH)) as koneksi:
        database.init_db(koneksi)

    # Database demo: skema + 24 transaksi contoh (hanya jika masih kosong).
    with closing(database.get_connection(database.DEMO_DB_PATH)) as koneksi:
        database.init_db(koneksi)
        database.seed_example_data(koneksi)
    return True


# ---------------------------------------------------------------------------
# Halaman
# ---------------------------------------------------------------------------
st.set_page_config(page_title="Untungin", page_icon="🐟", layout="wide")
st.markdown(CSS, unsafe_allow_html=True)
siapkan_database()

hari_ini = date.today()

# ----- Sidebar: jenis usaha dan periode -----
with st.sidebar:
    st.markdown("## Untungin")
    st.caption("Pencatat untung-rugi usaha kecil")
    mode_demo = st.toggle("Mode Demo (Data Contoh)", value=False)
    if mode_demo:
        st.caption(
            "Mode demo memakai database contoh terpisah. "
            "Data asli Anda tetap aman dan tidak berubah."
        )
    label_usaha = st.selectbox(
        "Jenis Usaha", [BUSINESS_LABELS[jenis] for jenis in BUSINESS_TYPES]
    )
    jenis_usaha = next(k for k, v in BUSINESS_LABELS.items() if v == label_usaha)
    periode = (
        st.pills(
            "Periode",
            list(analytics.PERIODS),
            default=analytics.PERIOD_DAILY,
            selection_mode="single",
        )
        or analytics.PERIOD_DAILY  # kalau pilihan dilepas, kembali ke Harian
    )

active_db = database.DEMO_DB_PATH if mode_demo else database.DB_PATH

st.title(f"Untung atau rugi {FRASA_JUDUL[periode]}?")
st.caption(f"{label_usaha} · {format_tanggal(hari_ini)}")

if "pesan_singkat" in st.session_state:
    st.toast(st.session_state.pop("pesan_singkat"))

kolom_kiri, kolom_kanan = st.columns([2, 3], gap="large")

# ----- Kiri: formulir catat transaksi -----
with kolom_kiri:
    st.subheader("Catat Transaksi")

    # Jenis transaksi ada DI LUAR form supaya pilihan kategori ikut berganti.
    label_jenis = (
        st.pills(
            "Jenis",
            [TX_TYPE_LABELS[t] for t in TX_TYPES],
            default=TX_TYPE_LABELS[TX_TYPE_EXPENSE],
            selection_mode="single",
            key="jenis_transaksi",
        )
        or TX_TYPE_LABELS[TX_TYPE_EXPENSE]
    )
    jenis_tx = next(k for k, v in TX_TYPE_LABELS.items() if v == label_jenis)

    with closing(database.get_connection(active_db)) as koneksi:
        pilihan_kategori = database.get_categories(koneksi, jenis_usaha, jenis_tx)

    with st.form("form_transaksi", clear_on_submit=True):
        nominal = st.number_input("Nominal (Rp)", min_value=0, step=1000, value=0)
        kategori = st.pills(
            "Kategori",
            pilihan_kategori,
            selection_mode="single",
            key=f"kategori_{jenis_usaha}_{jenis_tx}",
        )
        tanggal = st.date_input("Tanggal", value=hari_ini)
        catatan = st.text_input("Catatan (opsional)")
        kirim = st.form_submit_button(
            "Simpan Transaksi", type="primary", width="stretch"
        )

    if kirim:
        if not kategori:
            st.error("Pilih kategori dulu ya.")
        else:
            try:
                transaksi = Transaction(
                    date=tanggal,
                    tx_type=jenis_tx,
                    category=kategori,
                    amount=int(nominal),
                    business_type=jenis_usaha,
                    note=catatan.strip(),
                )
                with closing(database.get_connection(active_db)) as koneksi:
                    database.save_transaction(koneksi, transaksi)
                st.toast("Transaksi tersimpan.")
            except ValueError as galat:  # mis. nominal 0
                st.error(str(galat))

    with st.expander("+ Tambah Kategori"):
        with st.form("form_kategori", clear_on_submit=True):
            nama_baru = st.text_input(f"Nama kategori {label_jenis.lower()} baru")
            tambah = st.form_submit_button("Tambah")
        if tambah:
            try:
                with closing(database.get_connection(active_db)) as koneksi:
                    database.add_custom_category(
                        koneksi, jenis_usaha, jenis_tx, nama_baru
                    )
                st.session_state["pesan_singkat"] = "Kategori ditambahkan."
                st.rerun()
            except ValueError as galat:
                st.error(str(galat))

# ----- Data dibaca SETELAH form, supaya transaksi baru langsung ikut dihitung -----
with closing(database.get_connection(active_db)) as koneksi:
    baris = database.get_transactions(koneksi, business_type=jenis_usaha)
data = analytics.transactions_to_dataframe(baris)
ringkasan = analytics.get_period_summary(data, periode)
sebelumnya = analytics.get_period_summary(
    data, periode, tanggal_pembanding(periode, hari_ini)
)

# ----- Kanan: banner, kartu angka, grafik, daftar transaksi -----
with kolom_kanan:
    laba = ringkasan["laba_bersih"]
    masuk = ringkasan["total_pemasukan"]
    biaya = ringkasan["total_biaya"]
    status = ringkasan["status"]  # "Untung" / "Rugi" / "Impas"
    kelas = {"Untung": "untung", "Rugi": "rugi"}.get(status, "impas")

    judul = f"{FRASA_PERIODE[periode]} {status.lower()}"
    if laba != 0:
        judul += f" {format_rupiah(abs(laba))}"
    if laba < 0:
        rincian = (
            f"Pemasukan {format_rupiah(masuk)} lebih kecil dari "
            f"biaya {format_rupiah(biaya)}."
        )
    else:
        rincian = (
            f"Pemasukan {format_rupiah(masuk)} dikurangi "
            f"biaya {format_rupiah(biaya)}."
        )
    st.markdown(
        f'<div class="banner {kelas}"><h1>{judul}</h1><p>{rincian}</p></div>',
        unsafe_allow_html=True,
    )

    kolom_a, kolom_b, kolom_c = st.columns(3)
    kolom_a.metric(
        "Pemasukan",
        format_rupiah(masuk),
        delta=teks_selisih(masuk, sebelumnya["total_pemasukan"]),
    )
    kolom_b.metric(
        "Biaya",
        format_rupiah(biaya),
        delta=teks_selisih(biaya, sebelumnya["total_biaya"]),
        delta_color="inverse",  # biaya naik = merah
    )
    kolom_c.metric(
        "Laba bersih",
        format_rupiah(laba),
        delta=teks_selisih(laba, sebelumnya["laba_bersih"]),
    )
    st.caption(f"Panah menunjukkan perubahan dibanding {FRASA_PEMBANDING[periode]}.")

    st.subheader(f"Tren {periode}")
    tren = analytics.build_trend_dataframe(data, periode)
    if tren.empty:
        st.info("Belum ada transaksi untuk digambar.")
    else:
        grafik = charts.create_trend_chart(tren, title=f"Tren {periode}")
        terapkan_tema_grafik(grafik)
        st.plotly_chart(grafik, theme=None)

    st.subheader(f"Transaksi {FRASA_JUDUL[periode]}")
    dalam_periode = analytics.filter_by_period(data, periode)
    if dalam_periode.empty:
        st.caption("Belum ada transaksi pada periode ini.")
    else:
        dalam_periode = dalam_periode.sort_values("date", ascending=False)
        tampil = pd.DataFrame(
            {
                "Tanggal": dalam_periode["date"].apply(lambda t: format_tanggal(t.date())),
                "Kategori": dalam_periode["category"],
                "Catatan": dalam_periode["note"],
                "Nominal": [
                    format_rupiah(a if jenis == TX_TYPE_INCOME else -a)
                    for a, jenis in zip(dalam_periode["amount"], dalam_periode["tx_type"])
                ],
            }
        )
        st.dataframe(tampil, hide_index=True, width="stretch")

    # ----- Kelola transaksi: edit dan hapus -----
    with st.expander("Kelola Transaksi (Edit / Hapus)", expanded=False):
        if not baris:
            st.info("Belum ada transaksi untuk diedit atau dihapus.")
        else:
            id_terpilih = st.selectbox(
                "Pilih transaksi",
                [r["id"] for r in baris],
                format_func=lambda i: next(
                    f"#{r['id']} — {format_tanggal(date.fromisoformat(r['date']))} | "
                    f"{TX_TYPE_LABELS.get(r['tx_type'], r['tx_type'])} | "
                    f"{r['category']} | {format_rupiah(r['amount'])}"
                    for r in baris
                    if r["id"] == i
                ),
                key="transaksi_dikelola",
            )
            transaksi_lama = next(r for r in baris if r["id"] == id_terpilih)

            label_jenis_edit = (
                st.pills(
                    "Jenis",
                    [TX_TYPE_LABELS[t] for t in TX_TYPES],
                    default=TX_TYPE_LABELS[transaksi_lama["tx_type"]],
                    selection_mode="single",
                    key=f"edit_jenis_{id_terpilih}",
                )
                or TX_TYPE_LABELS[transaksi_lama["tx_type"]]
            )
            jenis_edit = next(
                k for k, v in TX_TYPE_LABELS.items() if v == label_jenis_edit
            )

            with closing(database.get_connection(active_db)) as koneksi:
                pilihan_kategori_edit = database.get_categories(
                    koneksi, jenis_usaha, jenis_edit
                )

            kategori_lama = transaksi_lama["category"]
            if kategori_lama not in pilihan_kategori_edit:
                pilihan_kategori_edit = [kategori_lama, *pilihan_kategori_edit]

            kategori_edit = st.selectbox(
                "Kategori",
                pilihan_kategori_edit,
                index=pilihan_kategori_edit.index(kategori_lama),
                key=f"edit_kategori_{id_terpilih}_{jenis_edit}",
            )
            tanggal_edit = st.date_input(
                "Tanggal",
                value=date.fromisoformat(transaksi_lama["date"]),
                key=f"edit_tanggal_{id_terpilih}",
            )
            nominal_edit = st.number_input(
                "Nominal (Rp)",
                min_value=0,
                step=1000,
                value=int(transaksi_lama["amount"]),
                key=f"edit_nominal_{id_terpilih}",
            )
            catatan_edit = st.text_input(
                "Catatan (opsional)",
                value=transaksi_lama["note"],
                key=f"edit_catatan_{id_terpilih}",
            )

            if st.button(
                "Simpan Perubahan",
                type="primary",
                key=f"simpan_edit_{id_terpilih}",
            ):
                try:
                    transaksi_baru = Transaction(
                        date=tanggal_edit,
                        tx_type=jenis_edit,
                        category=kategori_edit,
                        amount=int(nominal_edit),
                        business_type=jenis_usaha,
                        note=catatan_edit.strip(),
                        id=id_terpilih,
                    )
                    with closing(database.get_connection(active_db)) as koneksi:
                        berhasil = database.update_transaction(
                            koneksi, id_terpilih, transaksi_baru
                        )
                    if berhasil:
                        st.session_state["pesan_singkat"] = "Transaksi diperbarui."
                        st.rerun()
                    else:
                        st.error("Transaksi tidak ditemukan. Mungkin sudah dihapus.")
                except ValueError as galat:
                    st.error(str(galat))

            st.divider()
            konfirmasi_hapus = st.checkbox(
                "Konfirmasi hapus transaksi ini",
                key=f"konfirmasi_hapus_{id_terpilih}",
            )
            if st.button(
                "Hapus Transaksi",
                key=f"hapus_{id_terpilih}",
                disabled=not konfirmasi_hapus,
            ):
                with closing(database.get_connection(active_db)) as koneksi:
                    berhasil = database.delete_transaction(koneksi, id_terpilih)
                if berhasil:
                    st.session_state["pesan_singkat"] = "Transaksi dihapus."
                    st.rerun()
                else:
                    st.error("Transaksi tidak ditemukan. Mungkin sudah dihapus.")
