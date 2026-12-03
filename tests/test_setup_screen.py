"""Layar persiapan data saat star schema belum ada (mis. repo baru di-clone)."""
import pytest
from streamlit.testing.v1 import AppTest

from olist_bi.config import ROOT, STAR_TABLES
from olist_bi.dashboard import resources, setup_screen
from olist_bi.data.repository import load_star, missing_star_tables
from olist_bi.etl.extract import RAW_FILES, missing_raw_files
from synthetic import make_raw


def test_missing_star_tables_lists_all_when_empty(tmp_path):
    assert missing_star_tables(tmp_path) == list(STAR_TABLES)


def test_missing_star_tables_empty_when_complete(tmp_path):
    for t in STAR_TABLES:
        (tmp_path / f"{t}.csv").write_text("x")
    assert missing_star_tables(tmp_path) == []


def test_missing_raw_files_reports_only_absent_ones(tmp_path):
    (tmp_path / f"{RAW_FILES[0]}.csv").write_text("x")
    missing = missing_raw_files(tmp_path)
    assert f"{RAW_FILES[0]}.csv" not in missing and len(missing) == len(RAW_FILES) - 1


@pytest.fixture
def dirs(tmp_path, monkeypatch):
    import streamlit as st
    raw, star = tmp_path / "raw", tmp_path / "star"
    raw.mkdir()
    monkeypatch.setattr(setup_screen, "RAW_DIR", raw)
    monkeypatch.setattr(setup_screen, "STAR_DIR", star)
    monkeypatch.setattr(resources, "load_star", lambda: load_star(star))
    st.cache_data.clear()
    yield raw, star
    st.cache_data.clear()


def _app():
    return AppTest.from_file(str(ROOT / "app.py"), default_timeout=120).run()


def test_without_data_shows_guidance_not_a_traceback(dirs):
    at = _app()
    assert not at.exception                                   # bukan FileNotFoundError mentah
    assert any("belum ada" in e.value for e in at.error)
    assert any("belum ada" in w.value for w in at.warning)    # daftar CSV yang hilang
    assert not at.button                                      # CSV belum ada -> belum bisa membangun


def test_with_raw_csv_button_builds_data_and_opens_dashboard(dirs):
    raw, star = dirs
    make_raw(raw)
    at = _app()
    assert not at.exception and any("belum ada" in e.value for e in at.error)
    assert [b.label for b in at.button] == ["Bangun data sekarang"]

    at.button[0].click().run()
    assert not at.exception, [e.value for e in at.exception]
    assert missing_star_tables(star) == []                    # ETL benar-benar berjalan
    assert at.select_slider                                   # dashboard utama tampil (sidebar ada)
    assert not at.error
