import plotly.graph_objects as go
import streamlit as st

from olist_bi.analytics import customer as cu
from olist_bi.kpi import CSAT_TARGET, cx_kpis

from ..components import action_title, kpi_card
from ..context import PageContext
from ..formatters import fmt_num
from ..state import on_select_category
from ..theme import ACCENT, CONTRAST, GUIDE, MUTED, PLOT_CFG, style


def render(ctx: PageContext) -> None:
    fo, fi = ctx.fo, ctx.fi
    cx = cx_kpis(fo)
    c = st.columns(4)
    kpi_card(c[0], "Rata-rata Skor CSAT", f"{fmt_num(cx['csat'], 2)} / 5", "CUS-01", cx["csat"])
    kpi_card(c[1], "Ulasan Bintang 5", f"{fmt_num(cx['five'], 1)}%", "SUP-5S", cx["five"])
    kpi_card(c[2], "Detractors (bintang 1–2)", f"{fmt_num(cx['detractor'], 1)}%", "SUP-DET", cx["detractor"])
    kpi_card(c[3], "Review Response Rate", f"{fmt_num(cx['response'], 1)}%", "SUP-RESP", cx["response"],
             "ulasan berisi komentar")

    st.write("")
    rd = cu.review_by_delay(fo)
    dist, means = cu.score_dist_ontime_late(fo)
    if {"Tepat waktu", "Terlambat"} <= set(means.index):
        gap = means["Tepat waktu"] - means["Terlambat"]
        action_title(f"Keterlambatan Pengiriman Menurunkan Rata-Rata Skor Ulasan Hingga {fmt_num(gap, 1)} Poin",
                     f"Tepat waktu {fmt_num(means['Tepat waktu'], 2)} vs terlambat {fmt_num(means['Terlambat'], 2)}")
    a, b = st.columns(2)
    with a:
        colors = [ACCENT if x == "Tepat waktu" else CONTRAST for x in rd.delay_band]
        fig = go.Figure(go.Bar(x=rd.delay_band, y=rd.csat, marker_color=colors, customdata=rd[["orders"]],
                               text=[fmt_num(v, 2) for v in rd.csat], textposition="outside", cliponaxis=False,
                               hovertemplate="%{x}<br>CSAT: %{y:.2f}<br>Pesanan: %{customdata[0]:,}<extra></extra>"))
        fig.add_hline(y=CSAT_TARGET, line_dash="dot", line_color=GUIDE,
                      annotation_text=f"Target {fmt_num(CSAT_TARGET, 1)}", annotation_position="top right")
        fig.update_yaxes(title="Rata-rata skor ulasan", range=[0, 5])
        st.plotly_chart(style(fig, 330), use_container_width=True, config=PLOT_CFG)
    with b:
        fig = go.Figure()
        for grp, colr in [("Tepat waktu", ACCENT), ("Terlambat", CONTRAST)]:
            g = dist[dist.group == grp]
            fig.add_bar(x=g.review_score.astype(int).astype(str) + "★", y=g.share, name=grp, marker_color=colr,
                        hovertemplate=grp + " · %{x}: %{y:.1f}%<extra></extra>")
        fig.update_layout(barmode="group", bargap=.25, bargroupgap=.06)
        fig.update_yaxes(title="% ulasan dalam kelompok")
        st.plotly_chart(style(fig, 330), use_container_width=True, config=PLOT_CFG)

    mn = st.slider("Minimal ulasan per kategori", 30, 500, 100, 10)
    wc = cu.worst_categories(fo, fi, mn)
    if len(wc):
        w = wc.iloc[0]
        action_title(f"{w.category} Mendapat Skor Terendah ({fmt_num(w.csat, 2)}) dengan "
                     f"{fmt_num(w.detractor, 1)}% Detractors",
                     "10 kategori dengan rata-rata skor ulasan terendah. Klik batang untuk cross-filter.")
        d = wc.iloc[::-1]
        fig = go.Figure(go.Bar(
            x=d.csat, y=d.category, orientation="h", marker_color=[CONTRAST if i == len(d) - 1 else MUTED
                                                                    for i in range(len(d))],
            customdata=d[["category", "reviews", "detractor"]],
            text=[f"{fmt_num(v, 2)}" for v in d.csat], textposition="outside", cliponaxis=False,
            hovertemplate="<b>%{y}</b><br>CSAT: %{x:.2f}<br>Ulasan: %{customdata[1]:,}"
                          "<br>Detractors: %{customdata[2]:.1f}%<extra></extra>"))
        fig.update_xaxes(title="Rata-rata skor ulasan", range=[min(3, d.csat.min() - .2), 5])
        st.plotly_chart(style(fig, 360), use_container_width=True, config=PLOT_CFG, key="worst_cat",
                        on_select=lambda: on_select_category("worst_cat"), selection_mode="points")
