import streamlit as st

from olist_bi.config import MIN_SAMPLE_ORDERS
from olist_bi.kpi import rag, target_text

from .formatters import fmt_num
from .theme import RAG


def kpi_card(col, title: str, value_str: str, code: str, value, sub: str = "") -> None:
    color, icon, label = RAG[rag(code, value)]
    col.markdown(f"""
    <div class="kpi-card">
      <div class="kpi-title">{title}</div>
      <div class="kpi-value">{value_str}</div>
      <div class="kpi-sub">{target_text(code)}{' · ' + sub if sub else ''}</div>
      <span class="kpi-pill" style="border-color:{color};background:{color}26;">
        <span style="color:{color}">{icon}</span> {label}</span>
    </div>""", unsafe_allow_html=True)


def is_small_sample(n_orders: int) -> bool:
    """True jika ada data tetapi jumlah pesanan terkirim di bawah MIN_SAMPLE_ORDERS."""
    return 0 < n_orders < MIN_SAMPLE_ORDERS


def warn_if_small_sample(n_orders: int, scope: str = "filter aktif") -> None:
    """Peringatan agar judul otomatis dan persentase dari sampel kecil tidak disalahartikan."""
    if is_small_sample(n_orders):
        st.warning(f"Sampel kecil: hanya {fmt_num(n_orders)} pesanan terkirim pada {scope} "
                   f"(< {MIN_SAMPLE_ORDERS}). Persentase dan judul otomatis bisa menyesatkan.", icon="⚠️")


def action_title(title: str, sub: str = "") -> None:
    st.markdown(f'<p class="action-title">{title}</p>' + (f'<p class="action-sub">{sub}</p>' if sub else ""),
                unsafe_allow_html=True)
