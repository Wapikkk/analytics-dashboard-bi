import streamlit as st

from olist_bi.data.filters import apply_filters

from .components import warn_if_small_sample
from .context import Options, PageContext
from .formatters import fmt_num
from .pages import customer, drill_through, executive, logistics
from .resources import get_model
from .setup_screen import ensure_data
from .sidebar import render_sidebar
from .state import PAGES, init_state
from .theme import inject_css

ROUTES = {PAGES[0]: executive.render, PAGES[1]: logistics.render, PAGES[2]: customer.render,
          PAGES[3]: drill_through.render}


def run() -> None:
    st.set_page_config(page_title="Olist BI Dashboard", page_icon="📊", layout="wide")
    inject_css()
    init_state()
    ensure_data()

    model = get_model()
    options = Options.from_model(model)
    render_sidebar(options)

    s = st.session_state
    fo, fi, pay = apply_filters(model, s.f_ym, s.f_state, s.f_cat, s.f_status)
    _render_header(fo)
    if fo.empty:
        st.warning("Tidak ada data untuk kombinasi filter ini. Klik **Reset filter**.")
        st.stop()
    warn_if_small_sample(fo[fo.is_delivered == 1].order_id.nunique())

    ROUTES[s.page](PageContext(model=model, options=options, fo=fo, fi=fi, pay=pay))
    st.caption("Sumber: Brazilian E-Commerce Public Dataset by Olist (Kaggle). Ambang RAG bertanda 'asumsi' "
               "ditetapkan penulis — lihat KPI Definition Sheet di laporan.")


def _render_header(fo) -> None:
    s = st.session_state
    h1, h2 = st.columns([3, 2])
    h1.markdown(f"## {s.page.split('· ')[1]}")
    active = [f"{len(v)} {n}" for n, v in [("negara bagian", s.f_state), ("kategori", s.f_cat),
                                           ("status", s.f_status)] if v]
    h2.markdown(
        f"<div style='text-align:right;opacity:.75;font-size:.82rem;padding-top:14px'>"
        f"Dataset: Sep 2016 – Okt 2018 · Periode aktif: <b>{s.f_ym[0]} s.d. {s.f_ym[1]}</b><br>"
        f"Filter: {', '.join(active) if active else 'tidak ada'} · "
        f"{fmt_num(fo.order_id.nunique())} pesanan (semua status)</div>", unsafe_allow_html=True)
