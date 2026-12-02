import streamlit as st

from olist_bi.kpi import rag, target_text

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


def action_title(title: str, sub: str = "") -> None:
    st.markdown(f'<p class="action-title">{title}</p>' + (f'<p class="action-sub">{sub}</p>' if sub else ""),
                unsafe_allow_html=True)
