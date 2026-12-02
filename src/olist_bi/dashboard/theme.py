import streamlit as st

ACCENT = "#257de0"
CONTRAST = "#f47230"
MUTED = "#c4c4c4"
INK, INK2, GRID = "#191919", "#666666", "#e7e7e7"
RAG = {"green": ("#0aac23", "●", "Hijau"), "yellow": ("#fbb315", "▲", "Kuning"),
       "red": ("#dc3c3d", "✖", "Merah"), None: ("#999999", "–", "N/A")}

PLOT_CFG = {"displayModeBar": False}

_CSS = """
<style>
.block-container {padding-top: 4rem;}  /* bilah atas Streamlit setinggi ±3,75rem; jangan lebih kecil */
.kpi-card {background:#fff;border:1px solid #e7e7e7;border-radius:10px;padding:14px 16px;height:100%;}
.kpi-title {font-size:.82rem;color:#666;margin-bottom:4px;}
.kpi-value {font-size:1.7rem;font-weight:600;color:#191919;line-height:1.2;}
.kpi-sub {font-size:.78rem;color:#666;margin-top:6px;}
.kpi-pill {display:inline-block;font-size:.75rem;font-weight:600;padding:2px 8px;border-radius:999px;
           margin-top:8px;border:1px solid;}
.action-title {font-size:1.02rem;font-weight:600;color:#191919;margin:0 0 2px 0;}
.action-sub {font-size:.8rem;color:#666;margin:0 0 6px 0;}
</style>
"""


def inject_css() -> None:
    st.markdown(_CSS, unsafe_allow_html=True)


def style(fig, height: int = 340):
    fig.update_layout(template="simple_white", height=height, margin=dict(l=10, r=10, t=10, b=10),
                      font=dict(color=INK, size=12), hoverlabel=dict(bgcolor="white"),
                      legend=dict(orientation="h", y=1.08, x=0, title=None))
    fig.update_xaxes(showgrid=False, linecolor=GRID, tickfont=dict(color=INK2), title_font=dict(color=INK2))
    fig.update_yaxes(showgrid=True, gridcolor=GRID, linecolor=GRID, tickfont=dict(color=INK2),
                     title_font=dict(color=INK2))
    return fig
