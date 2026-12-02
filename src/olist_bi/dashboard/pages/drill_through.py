import streamlit as st

from olist_bi.kpi import CSAT_TARGET, OTD_TARGET, cx_kpis, logistics_kpis

from ..components import warn_if_small_sample
from ..context import PageContext
from ..formatters import fmt_brl, fmt_num


def render(ctx: PageContext) -> None:
    fo, fi, opt = ctx.fo, ctx.fi, ctx.options
    st.caption("Halaman rincian entitas. Bisa dibuka dari tombol/klik di halaman lain atau dipilih langsung di sini.")
    a, b = st.columns([1, 2])
    a.radio("Jenis entitas", ["Negara bagian", "Kategori", "Seller"], key="drill_type", horizontal=True)
    dtype = st.session_state.drill_type
    opts = {"Negara bagian": opt.states, "Kategori": opt.categories,
            "Seller": sorted(ctx.model["fi"].seller_id.dropna().unique())}[dtype]
    cur = st.session_state.drill_value
    idx = opts.index(cur) if cur in opts else 0
    val = b.selectbox(dtype, opts, index=idx)
    st.session_state.drill_value = val

    col = {"Negara bagian": "customer_state", "Kategori": "category", "Seller": "seller_id"}[dtype]
    efi = fi[fi[col] == val]
    efo = fo[fo.order_id.isin(efi.order_id)]
    if efo.empty:
        st.info("Tidak ada pesanan untuk entitas ini pada filter aktif.")
        return
    warn_if_small_sample(efo[efo.is_delivered == 1].order_id.nunique(), "entitas ini")
    if dtype == "Seller":
        s = ctx.model["ds"].set_index("seller_id").loc[val]
        st.markdown(f"**Seller** `{val}` · {s.seller_city}, {s.seller_state}")

    lg, cx = logistics_kpis(efo, efi), cx_kpis(efo)
    gmv = efi.loc[efi.is_delivered == 1, "gross_value"].sum()
    c = st.columns(4)
    c[0].metric("GMV", fmt_brl(gmv))
    c[1].metric("Pesanan", fmt_num(efo.order_id.nunique()))
    c[2].metric("On-time delivery", f"{fmt_num(lg['otd'], 1)}%",
                f"{fmt_num(lg['otd'] - OTD_TARGET, 1)} pp vs target", delta_color="normal")
    c[3].metric("CSAT", fmt_num(cx["csat"], 2), f"{fmt_num(cx['csat'] - CSAT_TARGET, 2)} vs target")

    t1, t2, t3 = st.tabs(["Produk terlaris", "Daftar seller", "Riwayat ulasan"])
    with t1:
        p = (efi[efi.is_delivered == 1].groupby(["product_id", "category"])
             .agg(terjual=("order_item_id", "size"), revenue=("price", "sum"), csat=("review_score", "mean"))
             .sort_values("revenue", ascending=False).head(20).reset_index())
        st.dataframe(p, hide_index=True, width="stretch", column_config={
            "revenue": st.column_config.NumberColumn("Revenue (BRL)", format="%.2f"),
            "csat": st.column_config.NumberColumn("CSAT", format="%.2f")})
    with t2:
        s = (efi[efi.is_delivered == 1].drop_duplicates(["order_id", "seller_id"])
             .groupby(["seller_id", "seller_city", "seller_state"])
             .agg(pesanan=("order_id", "size"), late_rate=("is_late", "mean"), csat=("review_score", "mean"))
             .sort_values("pesanan", ascending=False).head(30).reset_index())
        s["late_rate"] *= 100
        st.dataframe(s, hide_index=True, width="stretch", column_config={
            "late_rate": st.column_config.NumberColumn("% Terlambat", format="%.1f%%"),
            "csat": st.column_config.NumberColumn("CSAT", format="%.2f")})
    with t3:
        only_neg = st.checkbox("Hanya ulasan negatif (1–2★)", value=True)
        r = efo.dropna(subset=["review_comment_message"])
        if only_neg:
            r = r[r.review_score <= 2]
        r = r.sort_values("review_creation_date", ascending=False)[
            ["review_creation_date", "review_score", "is_late", "review_comment_title", "review_comment_message"]]
        r["is_late"] = r.is_late.map({1: "Terlambat", 0: "Tepat waktu"})
        st.dataframe(r.head(100), hide_index=True, width="stretch", column_config={
            "review_creation_date": st.column_config.DateColumn("Tanggal"), "review_score": "Skor",
            "is_late": "Pengiriman", "review_comment_title": "Judul", "review_comment_message": "Komentar (PT-BR)"})
