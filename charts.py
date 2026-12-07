"""Pembuatan grafik tren keuangan dengan Plotly."""

from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go

TREND_COLUMNS = ["periode", "pemasukan", "biaya", "laba_bersih"]

CHART_COLORS = {
    "pemasukan": "#2E7D32",    # hijau
    "biaya": "#C62828",        # merah
    "laba_bersih": "#1565C0",  # biru
}

CHART_LABELS = {
    "pemasukan": "Pemasukan",
    "biaya": "Biaya",
    "laba_bersih": "Laba Bersih",
}


def create_trend_chart(
    data: pd.DataFrame,
    title: str = "Tren Keuangan Untungin",
) -> go.Figure:
    """Membuat grafik garis tren pemasukan, biaya, dan laba bersih.

    Parameter:
        data: DataFrame hasil ``analytics.build_trend_dataframe`` dengan kolom
            ``periode``, ``pemasukan``, ``biaya``, dan ``laba_bersih``.
        title: Judul grafik.

    Output:
        ``plotly.graph_objects.Figure`` yang siap ditampilkan dengan
        ``st.plotly_chart(fig, use_container_width=True)``.

    Raises:
        ValueError: Jika kolom yang dibutuhkan tidak lengkap.
    """
    missing = [column for column in TREND_COLUMNS if column not in data.columns]
    if missing:
        raise ValueError(f"Kolom data grafik tidak lengkap: {missing}")

    figure = go.Figure()

    for column in ("pemasukan", "biaya", "laba_bersih"):
        figure.add_trace(
            go.Scatter(
                x=data["periode"],
                y=data[column],
                mode="lines+markers",
                name=CHART_LABELS[column],
                line={"color": CHART_COLORS[column], "width": 2},
            )
        )

    figure.update_layout(
        title=title,
        xaxis_title="Periode",
        yaxis_title="Nominal (Rp)",
        hovermode="x unified",
        legend_title_text="Keterangan",
        template="plotly_white",
        separators=",.",
        yaxis={
            "tickprefix": "Rp",
            "tickformat": ",.0f",
        },
    )
    return figure
