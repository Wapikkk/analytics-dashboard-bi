"""Layar persiapan data: dipakai saat star schema belum dibangun (mis. repo baru di-clone)."""
import streamlit as st

from olist_bi.config import RAW_DIR, STAR_DIR
from olist_bi.data.repository import missing_star_tables
from olist_bi.etl import run as run_etl
from olist_bi.etl.extract import missing_raw_files


def ensure_data() -> None:
    """Hentikan aplikasi dengan panduan yang jelas jika data star schema belum tersedia."""
    if not missing_star_tables(STAR_DIR):
        return

    st.title("Data belum siap")
    st.error("Hasil ETL (star schema) belum ada di `data/star`. Folder ini tidak ikut git karena berukuran "
             "besar, jadi perlu dibangun dari CSV Olist di komputer ini.")

    raw_missing = missing_raw_files(RAW_DIR)
    if raw_missing:
        st.markdown(
            "**Langkah 1.** Unduh *Brazilian E-Commerce Public Dataset by Olist* (Kaggle) dan letakkan "
            f"9 berkas CSV-nya di `{RAW_DIR}`.\n\n**Langkah 2.** Muat ulang halaman ini.")
        st.warning("Berkas CSV yang belum ada: " + ", ".join(f"`{f}`" for f in raw_missing))
    else:
        st.success("Seluruh CSV mentah sudah ada di `data/raw`.")
        st.markdown("Klik tombol di bawah untuk membangun star schema (sekitar 1 menit, hanya sekali).")
        if st.button("Bangun data sekarang", type="primary"):
            with st.spinner("Menjalankan ETL…"):
                run_etl(RAW_DIR, STAR_DIR)
            st.cache_data.clear()
            st.rerun()
    st.caption("Alternatif lewat terminal: `python -m olist_bi.etl` (setelah `pip install -e .`).")
    st.stop()
