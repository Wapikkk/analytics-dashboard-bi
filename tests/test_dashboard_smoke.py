import pytest
from streamlit.testing.v1 import AppTest

from olist_bi.config import ROOT
from olist_bi.dashboard.state import PAGES
from olist_bi.data.repository import load_star
from olist_bi.etl import run
from synthetic import make_raw


@pytest.fixture(scope="module")
def star_dir(tmp_path_factory):
    base = tmp_path_factory.mktemp("smoke")
    make_raw(base / "raw")
    run(base / "raw", base / "star")
    return base / "star"


@pytest.fixture
def app(star_dir, monkeypatch):
    import streamlit as st

    from olist_bi.dashboard import resources
    monkeypatch.setattr(resources, "load_star", lambda: load_star(star_dir))
    st.cache_data.clear()
    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=120)
    yield at.run()
    st.cache_data.clear()


def _no_exception(at):
    assert not at.exception, [e.value for e in at.exception]


def test_period_slider_is_a_range(app):
    _no_exception(app)
    assert len(app.select_slider[0].proto.default) == 2  # dua ujung = slider rentang
    assert isinstance(app.session_state["f_ym"], tuple)


@pytest.mark.parametrize("page", PAGES)
def test_switching_pages_keeps_period_a_tuple(app, page):
    app.session_state["page"] = page
    app.run()
    _no_exception(app)
    assert isinstance(app.session_state["f_ym"], tuple) and len(app.session_state["f_ym"]) == 2


def test_slider_change_then_reset(app):
    initial = tuple(app.select_slider[0].value)
    lo, hi = app.select_slider[0].options[2], app.select_slider[0].options[-3]
    app.select_slider[0].set_range(lo, hi).run()
    _no_exception(app)
    assert app.session_state["f_ym"] == (lo, hi)
    app.session_state["page"] = PAGES[1]
    app.run()
    _no_exception(app)
    next(b for b in app.button if "Reset" in b.label).click().run()
    _no_exception(app)
    assert tuple(app.select_slider[0].value) == initial


def test_small_sample_warning_is_shown(app):
    # data sintetis hanya berisi ±240 pesanan terkirim (< MIN_SAMPLE_ORDERS)
    assert any("Sampel kecil" in w.value for w in app.warning)
