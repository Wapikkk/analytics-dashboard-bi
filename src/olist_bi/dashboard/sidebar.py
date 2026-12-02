import streamlit as st

from .context import Options
from .state import PAGES, reset_filters


def render_sidebar(opt: Options) -> None:
    with st.sidebar:
        st.markdown("### 📊 Olist BI Dashboard")
        st.radio("Halaman", PAGES, key="page", label_visibility="collapsed")
        st.divider()
        st.markdown("**Filter global**")
        st.select_slider("Periode (tahun-bulan)", options=opt.year_months, value=opt.default_range, key="f_ym")
        st.multiselect("Negara bagian (customer_state)", opt.states, key="f_state", placeholder="Semua")
        st.multiselect("Kategori produk", opt.categories, key="f_cat", placeholder="Semua")
        st.multiselect("Status pesanan", opt.statuses, key="f_status", placeholder="Semua")
        st.button("↺ Reset filter", on_click=reset_filters, use_container_width=True)
        st.caption("Klik batang kategori atau wilayah peta untuk cross-filter. "
                   "Klik baris tabel seller untuk drill-through.")
