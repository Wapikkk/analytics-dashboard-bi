import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from olist_bi.analytics import logistics as lg_an
from olist_bi.kpi import OTD_TARGET, logistics_kpis

from ..components import action_title, kpi_card
from ..context import PageContext
from ..formatters import fmt_num
from ..resources import get_geojson
from ..state import go_drill, on_select_seller, on_select_state
from ..theme import ACCENT, CONTRAST, GUIDE, GUIDE_SOFT, PLOT_CFG, style


def render(ctx: PageContext) -> None:
    fo, fi = ctx.fo, ctx.fi
    lg = logistics_kpis(fo, fi)
    c = st.columns(4)
    kpi_card(c[0], "On-Time Delivery Rate", f"{fmt_num(lg['otd'], 1)}%", "INT-01", lg["otd"])
    kpi_card(c[1], "Rata-rata Durasi Pengiriman", f"{fmt_num(lg['lead'], 1)} hari", "INT-02", lg["lead"])
    kpi_card(c[2], "Total Pesanan Terlambat", fmt_num(lg["late_n"]), "SUP-LATE", lg["late_rate"],
             f"{fmt_num(lg['late_rate'], 1)}% dari terkirim")
    kpi_card(c[3], "Rasio Ongkir / Nilai Barang", f"{fmt_num(lg['freight_ratio'], 1)}%", "SUP-FRT",
             lg["freight_ratio"])

    st.write("")
    a, b = st.columns([1.1, 1])
    with a:
        _state_map(ctx)
    with b:
        _distance_charts(fi)
    _otd_trend(fo)
    _detail_tables(fi)


def _state_map(ctx: PageContext) -> None:
    fo, fi = ctx.fo, ctx.fi
    sl = lg_an.state_logistics(fo, fi)
    metric = st.radio("Metrik peta", ["% Terlambat", "Volume pesanan"], horizontal=True)
    mcol = "late_rate" if metric == "% Terlambat" else "orders"
    worst = sl.dropna(subset=["late_rate"]).query("orders >= 100").sort_values("late_rate", ascending=False)
    if len(worst) and metric == "% Terlambat":
        w = worst.iloc[0]
        reg = fo.loc[fo.customer_state == w.customer_state, "customer_region"].iloc[0]
        action_title(f"{w.customer_state} ({reg}) Paling Rawan: {fmt_num(w.late_rate, 1)}% Pesanan Terlambat",
                     "Klik wilayah untuk memfilter dashboard. Arahkan kursor untuk detail.")
    else:
        top = sl.sort_values("orders", ascending=False).head(3)
        share = top.orders.sum() / sl.orders.sum() * 100
        action_title(f"{', '.join(top.customer_state)} Menyerap {fmt_num(share, 1)}% Volume Pesanan",
                     "Klik wilayah untuk memfilter dashboard.")
    scale = "Oranges" if mcol == "late_rate" else "Blues"
    custom = sl[["customer_state", "orders", "late_rate", "lead", "avg_freight", "csat"]]
    hover = ("<b>%{customdata[0]}</b><br>Pesanan: %{customdata[1]:,}<br>Terlambat: %{customdata[2]:.1f}%"
             "<br>Lead time: %{customdata[3]:.1f} hari<br>Rata-rata ongkir: R$ %{customdata[4]:.2f}"
             "<br>CSAT: %{customdata[5]:.2f}<extra></extra>")
    gj = get_geojson()
    if gj:
        fig = go.Figure(go.Choropleth(
            geojson=gj, locations=sl.customer_state, featureidkey="properties.sigla", z=sl[mcol],
            colorscale=scale, customdata=custom, hovertemplate=hover, marker_line_color="white",
            colorbar=dict(title=metric, thickness=10)))
        fig.update_geos(fitbounds="locations", visible=False)
    else:  # fallback offline: bubble map di centroid negara bagian
        cen = ctx.model["dc"].groupby("customer_state")[["customer_lat", "customer_lng"]].mean()
        s2 = sl.join(cen, on="customer_state")
        fig = go.Figure(go.Scattergeo(
            lat=s2.customer_lat, lon=s2.customer_lng, text=s2.customer_state, customdata=custom,
            mode="markers+text", textposition="top center", hovertemplate=hover,
            marker=dict(size=(s2.orders / s2.orders.max()) ** .5 * 45 + 6, color=s2[mcol], colorscale=scale,
                        line=dict(color="white", width=1), colorbar=dict(title=metric, thickness=10))))
        fig.update_geos(fitbounds="locations", showcountries=True, countrycolor=GUIDE_SOFT, showland=True,
                        landcolor="rgba(128,128,128,0.18)")
        st.caption("GeoJSON Brasil tidak dapat diunduh — menampilkan peta gelembung sebagai pengganti.")
    st.plotly_chart(style(fig, 420), use_container_width=True, config=PLOT_CFG, key="map_sel",
                    on_select=on_select_state, selection_mode="points")
    if st.session_state.f_state and len(st.session_state.f_state) == 1:
        st.button(f"Lihat profil negara bagian **{st.session_state.f_state[0]}** →", on_click=go_drill,
                  args=("Negara bagian", st.session_state.f_state[0]))


def _distance_charts(fi: pd.DataFrame) -> None:
    bands, corr, _ = lg_an.distance_bands(fi)
    if len(bands) >= 2:
        ratio = bands.lead.iloc[-1] / bands.lead.iloc[0]
        action_title(f"Pesanan Jarak Jauh Butuh {fmt_num(ratio, 1)}x Lebih Lama dari Pesanan Lokal",
                     f"Jarak seller → pelanggan (haversine). Korelasi jarak vs lead time r = {fmt_num(corr, 2)}")
    fig = go.Figure(go.Bar(x=bands.band.astype(str), y=bands.lead, marker_color=ACCENT,
                           customdata=bands[["orders", "late_rate"]],
                           text=[f"{fmt_num(v, 1)} hr" for v in bands.lead], textposition="outside",
                           cliponaxis=False,
                           hovertemplate="%{x}<br>Lead time: %{y:.1f} hari<br>Pesanan: %{customdata[0]:,}"
                                         "<br>Terlambat: %{customdata[1]:.1f}%<extra></extra>"))
    fig.update_yaxes(title="Rata-rata lead time (hari)", rangemode="tozero")
    st.plotly_chart(style(fig, 230), use_container_width=True, config=PLOT_CFG)
    fig = go.Figure(go.Scatter(x=bands.band.astype(str), y=bands.late_rate, mode="lines+markers+text",
                               line=dict(color=CONTRAST, width=2), marker=dict(size=8),
                               text=[f"{fmt_num(v, 1)}%" for v in bands.late_rate], textposition="top center",
                               hovertemplate="%{x}<br>Terlambat: %{y:.1f}%<extra></extra>"))
    fig.update_yaxes(title="% terlambat", rangemode="tozero")
    st.plotly_chart(style(fig, 200), use_container_width=True, config=PLOT_CFG)


def _otd_trend(fo: pd.DataFrame) -> None:
    """Tren OTD bulanan dengan anotasi anomali."""
    d = lg_an.monthly_otd(fo)
    if len(d) < 2:
        return
    low = d.loc[d.otd.idxmin()]
    action_title(f"OTD Anjlok ke {fmt_num(low.otd, 1)}% pada {low.YearMonth} — Titik Terlemah Periode Ini",
                 f"Garis putus-putus = target {OTD_TARGET:g}% (KPI-INT-01)")
    fig = go.Figure(go.Scatter(x=d.YearMonth, y=d.otd, mode="lines+markers", line=dict(color=ACCENT, width=2),
                               marker=dict(size=8), hovertemplate="%{x}: %{y:.1f}%<extra></extra>"))
    fig.add_hline(y=OTD_TARGET, line_dash="dot", line_color=GUIDE)
    fig.add_annotation(x=low.YearMonth, y=low.otd, text=f"{fmt_num(low.otd, 1)}%", showarrow=True,
                       arrowhead=0, ay=30, font=dict(size=11))
    fig.update_yaxes(title="OTD (%)")
    st.plotly_chart(style(fig, 230), use_container_width=True, config=PLOT_CFG)


def _detail_tables(fi: pd.DataFrame) -> None:
    t1, t2 = st.tabs(["Seller dengan keterlambatan tertinggi", "Rute logistik terburuk"])
    with t1:
        mn = st.slider("Minimal pesanan per seller", 10, 200, 50, 10)
        ws = lg_an.worst_sellers(fi, mn)
        st.session_state["_seller_ids"] = ws.seller_id.tolist()
        st.caption("Pilih satu baris untuk drill-through ke profil seller.")
        st.dataframe(
            ws.assign(seller=ws.seller_id.str[:10] + "…").drop(columns="seller_id")[
                ["seller", "seller_city", "seller_state", "orders", "late_rate", "lead", "csat"]],
            hide_index=True, use_container_width=True, key="seller_tbl", on_select=on_select_seller,
            selection_mode="single-row",
            column_config={
                "seller": "Seller ID", "seller_city": "Kota", "seller_state": "UF", "orders": "Pesanan",
                "late_rate": st.column_config.ProgressColumn("% Terlambat", format="%.1f%%", min_value=0,
                                                             max_value=max(40, ws.late_rate.max() if len(ws) else 40)),
                "lead": st.column_config.NumberColumn("Lead time (hari)", format="%.1f"),
                "csat": st.column_config.NumberColumn("CSAT", format="%.2f")})
    with t2:
        wr = lg_an.worst_routes(fi, 200 if fi.order_id.nunique() > 20000 else 30)
        st.dataframe(wr, hide_index=True, use_container_width=True, column_config={
            "route": "Rute (seller → pelanggan)", "orders": "Pesanan",
            "late_rate": st.column_config.ProgressColumn("% Terlambat", format="%.1f%%", min_value=0, max_value=40),
            "lead": st.column_config.NumberColumn("Lead time (hari)", format="%.1f"),
            "distance": st.column_config.NumberColumn("Median jarak (km)", format="%.0f")})
