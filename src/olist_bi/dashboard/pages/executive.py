import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from olist_bi.analytics import sales
from olist_bi.kpi import KPI, cx_kpis, exec_kpis, logistics_kpis, rag, target_text

from ..components import action_title, kpi_card
from ..context import PageContext
from ..formatters import fmt_brl, fmt_num
from ..state import go_drill, on_select_category
from ..theme import ACCENT, CONTRAST, INK, MUTED, PLOT_CFG, RAG, style


def render(ctx: PageContext) -> None:
    fo, fi, pay = ctx.fo, ctx.fi, ctx.pay
    e = exec_kpis(fo, fi, pay)
    ref = e["ref_month"] or "-"
    c = st.columns(4)
    kpi_card(c[0], "Total GMV (pesanan delivered)", fmt_brl(e["gmv"]), "FIN-01", e["gmv_mom"],
             f"MoM {ref}: {fmt_num(e['gmv_mom'], 1)}%")
    kpi_card(c[1], "Total Pesanan (delivered)", fmt_num(e["orders"]), "SUP-ORD", e["orders_mom"],
             f"MoM {ref}: {fmt_num(e['orders_mom'], 1)}%")
    kpi_card(c[2], "Average Order Value", fmt_brl(e["aov"]), "FIN-02", e["aov"])
    kpi_card(c[3], "Repeat Order Rate", f"{fmt_num(e['repeat'], 1)}%", "CUS-02", e["repeat"],
             "pelanggan dengan >1 pesanan")

    with st.expander("Balanced Scorecard — ringkasan 7 KPI utama"):
        lg, cx = logistics_kpis(fo, fi), cx_kpis(fo)
        vals = {"FIN-01": e["gmv_mom"], "FIN-02": e["aov"], "CUS-01": cx["csat"], "CUS-02": e["repeat"],
                "INT-01": lg["otd"], "INT-02": lg["lead"], "LRN-01": e["seller_mom"]}
        rows = []
        for code, v in vals.items():
            k = KPI[code]
            _, icon, lab = RAG[rag(code, v)]
            rows.append({"Kode": f"KPI-{code}", "KPI": k.name, "Perspektif BSC": k.persp,
                         "Aktual": f"{fmt_num(v, 2)} {k.unit}", "Target": target_text(code),
                         "Status": f"{icon} {lab}"})
        st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True)

    _trend_section(fo, fi)
    _category_and_payment_section(fi, pay)


def _trend_section(fo: pd.DataFrame, fi: pd.DataFrame) -> None:
    """Tren waktu dengan hierarki Year -> Quarter -> Month."""
    st.write("")
    lvl_col, yr_col, _ = st.columns([2, 1.2, 3])
    level = lvl_col.radio("Hierarki waktu", ["Tahun", "Kuartal", "Bulan"], index=2, horizontal=True)
    years = sorted(fo.Year.dropna().astype(int).unique())
    yr = yr_col.selectbox("Drill ke tahun", ["Semua"] + years, disabled=level == "Tahun")
    tfo, tfi = (fo, fi) if yr == "Semua" or level == "Tahun" else (fo[fo.Year == yr], fi[fi.Year == yr])
    t = sales.trend(tfo, tfi, level)

    peak = t.loc[t.gmv.idxmax()] if len(t) else None
    title = "Tren GMV & volume pesanan"
    if peak is not None and level == "Bulan" and "2017-11" in set(t.period):
        title = "Black Friday Mendongkrak GMV November 2017"
        late18 = t[t.period.str.startswith("2018")]
        if len(late18) >= 4 and late18.gmv.max() < late18.gmv.iloc[0] * 1.10:
            title += " — Sepanjang 2018 GMV Cenderung Stagnan"
    elif peak is not None:
        title = f"GMV Tertinggi Terjadi pada {peak.period} ({fmt_brl(peak.gmv)})"
    action_title(title, "Dua grafik terpisah (bukan dual-axis) agar skala GMV dan jumlah pesanan tidak menyesatkan.")

    g1, g2 = st.columns(2)
    for col, ycol, lab, fmt in [(g1, "gmv", "GMV (BRL)", ",.0f"), (g2, "orders", "Jumlah pesanan", ",.0f")]:
        fig = go.Figure(go.Scatter(x=t.period, y=t[ycol], mode="lines+markers",
                                   line=dict(color=ACCENT, width=2), marker=dict(size=8),
                                   hovertemplate="%{x}<br>" + lab + ": %{y:" + fmt + "}<extra></extra>"))
        if level == "Bulan" and "2017-11" in set(t.period):
            yv = t.loc[t.period == "2017-11", ycol].iloc[0]
            fig.add_annotation(x="2017-11", y=yv, text="Black Friday<br>24 Nov 2017", showarrow=True,
                               arrowhead=0, ax=-50, ay=-35, font=dict(size=11, color=INK))
        fig.update_layout(hovermode="x unified")
        fig.update_yaxes(title=lab, rangemode="tozero")
        col.plotly_chart(style(fig, 300), use_container_width=True, config=PLOT_CFG)


def _category_and_payment_section(fi: pd.DataFrame, pay: pd.DataFrame) -> None:
    a, b = st.columns([1.25, 1])
    with a:
        tc = sales.top_categories(fi)
        if len(tc):
            top3 = tc.head(3).share.sum()
            action_title(f"Top 3 Kategori ({', '.join(tc.category.head(3))}) Menyumbang {fmt_num(top3, 1)}% Revenue",
                         "Klik batang untuk memfilter seluruh dashboard ke kategori itu.")
            d = tc.iloc[::-1]
            colors = [ACCENT if i >= len(d) - 3 else MUTED for i in range(len(d))]
            fig = go.Figure(go.Bar(
                x=d.revenue, y=d.category, orientation="h", marker_color=colors, customdata=d[["category"]],
                text=[f"{fmt_num(s, 1)}%" for s in d.share], textposition="outside", cliponaxis=False,
                hovertemplate="<b>%{y}</b><br>Revenue: R$ %{x:,.0f}<extra></extra>"))
            fig.update_xaxes(title="Revenue (BRL, price)")
            st.plotly_chart(style(fig, 380), use_container_width=True, config=PLOT_CFG, key="cat_bar",
                            on_select=lambda: on_select_category("cat_bar"), selection_mode="points")
            if st.session_state.f_cat:
                st.button(f"Lihat profil kategori **{st.session_state.f_cat[0]}** →",
                          on_click=go_drill, args=("Kategori", st.session_state.f_cat[0]))
    with b:
        pm = sales.payment_mix(pay)
        if len(pm):
            lead = pm.iloc[0]
            action_title(f"{lead.payment_type.replace('_', ' ').title()} Mendominasi: "
                         f"{fmt_num(lead.share, 1)}% Pesanan", "Distribusi metode pembayaran (jumlah pesanan)")
            fig = go.Figure(go.Pie(labels=pm.payment_type, values=pm.orders, hole=.6, sort=False,
                                   marker=dict(colors=[ACCENT, CONTRAST, "#00b894", "#f2a600"][:len(pm)],
                                               line=dict(color="white", width=2)),
                                   textinfo="label+percent", textposition="outside",
                                   hovertemplate="%{label}: %{value:,} pesanan<extra></extra>"))
            fig.update_layout(showlegend=False)
            st.plotly_chart(style(fig, 210), use_container_width=True, config=PLOT_CFG)
            ip = sales.installment_profile(pay)
            inst = 100 - ip.loc[ip.installment_band == "1x (lunas)", "share"].sum()
            st.markdown(f'<p class="action-sub"><b>{fmt_num(inst, 1)}%</b> transaksi kartu kredit dicicil</p>',
                        unsafe_allow_html=True)
            fig = go.Figure(go.Bar(x=ip.installment_band, y=ip.share, marker_color=ACCENT,
                                   text=[f"{fmt_num(v, 1)}%" for v in ip.share], textposition="outside",
                                   cliponaxis=False, hovertemplate="%{x}: %{y:.1f}%<extra></extra>"))
            fig.update_yaxes(title="% transaksi kartu kredit", showticklabels=False)
            st.plotly_chart(style(fig, 170), use_container_width=True, config=PLOT_CFG)
