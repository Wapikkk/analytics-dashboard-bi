import streamlit as st

ACCENT = "#257de0"
CONTRAST = "#f47230"
MUTED = "#a3a9b3"      # data yang tidak disorot; terbaca di latar terang maupun gelap
# Garis bantu netral (abu semi-transparan) agar tetap terlihat di tema terang dan gelap.
# Warna teks, sumbu, dan latar grafik sengaja TIDAK diatur di sini: Streamlit menyesuaikannya dengan tema aktif.
GUIDE = "rgba(128,128,128,0.85)"
GUIDE_SOFT = "rgba(128,128,128,0.35)"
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
           margin-top:8px;border:1px solid;color:#191919;}
/* kartu putih: teks gelap; warna status ada di ikon dan border */
/* judul/subjudul mewarisi warna teks tema (tanpa warna tetap) agar terbaca di tema terang & gelap */
.action-title {font-size:1.02rem;font-weight:600;margin:0 0 2px 0;}
.action-sub {font-size:.8rem;opacity:.75;margin:0 0 6px 0;}
</style>
"""


def inject_css() -> None:
    st.markdown(_CSS, unsafe_allow_html=True)


def style(fig, height: int = 340):
    fig.update_layout(height=height, margin=dict(l=10, r=10, t=10, b=10), font=dict(size=12),
                      # tooltip selalu putih + teks gelap: terbaca di atas grafik tema apa pun
                      hoverlabel=dict(bgcolor="white", font=dict(color="#191919", size=12)),
                      legend=dict(orientation="h", y=1.08, x=0, title=None))
    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(showgrid=True)
    fig.update_geos(bgcolor="rgba(0,0,0,0)")  # peta transparan, bukan kotak putih
    return fig
