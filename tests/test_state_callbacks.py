import types

import pytest

from olist_bi.dashboard import state


class AttrDict(dict):
    __getattr__ = dict.get

    def __setattr__(self, k, v):
        self[k] = v


@pytest.fixture
def ss(monkeypatch):
    session = AttrDict()
    monkeypatch.setattr(state, "st", types.SimpleNamespace(session_state=session))
    return session


def test_init_state_does_not_seed_period(ss):
    state.init_state()
    assert "f_ym" not in ss # period diatur oleh slider (value=), bukan session state
    assert ss["page"] == state.PAGES[0] and ss["f_state"] == []


def test_init_state_keeps_existing_values(ss):
    ss["page"] = state.PAGES[2]
    state.init_state()
    assert ss["page"] == state.PAGES[2]


def test_category_click_sets_filter(ss):
    ss["cat_bar"] = {"selection": {"points": [{"customdata": ["health_beauty"]}]}}
    state.on_select_category("cat_bar")
    assert ss["f_cat"] == ["health_beauty"]


def test_category_click_on_worst_categories_chart_takes_first_customdata(ss):
    # grafik "kategori skor terendah" membawa customdata [kategori, jumlah ulasan, % detractors]
    ss["worst_cat"] = {"selection": {"points": [{"customdata": ["office_furniture", 1239, 21.7]}]}}
    state.on_select_category("worst_cat")
    assert ss["f_cat"] == ["office_furniture"]


@pytest.mark.parametrize("event", [None, {}, {"selection": {"points": []}}, "bukan-dict"])
def test_category_click_without_selection_changes_nothing(ss, event):
    ss["f_cat"] = ["auto"]
    ss["cat_bar"] = event
    state.on_select_category("cat_bar")
    assert ss["f_cat"] == ["auto"]


def test_state_click_on_choropleth_prefers_location_over_customdata(ss):
    ss["map_sel"] = {"selection": {"points": [{"location": "SP", "customdata": ["ZZ", 1, 2, 3, 4, 5]}]}}
    state.on_select_state()
    assert ss["f_state"] == ["SP"]


def test_state_click_on_bubble_map_falls_back_to_customdata(ss):
    ss["map_sel"] = {"selection": {"points": [{"customdata": ["RJ", 1, 2, 3, 4, 5]}]}}
    state.on_select_state()
    assert ss["f_state"] == ["RJ"]


def test_state_click_without_selection_changes_nothing(ss):
    ss["f_state"] = ["MG"]
    state.on_select_state() # tidak ada event sama sekali
    assert ss["f_state"] == ["MG"]


def test_go_drill_opens_profile_page(ss):
    state.go_drill("Kategori", "health_beauty")
    assert (ss["drill_type"], ss["drill_value"], ss["page"]) == ("Kategori", "health_beauty", state.PAGES[3])


def test_seller_row_click_drills_to_that_seller(ss):
    ss["_seller_ids"] = ["s_a", "s_b", "s_c"]
    ss["seller_tbl"] = {"selection": {"rows": [2]}}  # baris ke-3, bukan baris pertama
    state.on_select_seller()
    assert (ss["drill_type"], ss["drill_value"], ss["page"]) == ("Seller", "s_c", state.PAGES[3])


def test_seller_click_with_several_rows_uses_the_first(ss):
    ss["_seller_ids"] = ["s_a", "s_b", "s_c"]
    ss["seller_tbl"] = {"selection": {"rows": [1, 2]}}
    state.on_select_seller()
    assert ss["drill_value"] == "s_b"


@pytest.mark.parametrize("event", [None, {"selection": {"rows": []}}])
def test_seller_click_without_row_changes_nothing(ss, event):
    ss["_seller_ids"] = ["s_a"]
    ss["page"] = state.PAGES[1]
    ss["seller_tbl"] = event
    state.on_select_seller()
    assert ss["page"] == state.PAGES[1] and "drill_value" not in ss


def test_reset_filters_clears_everything(ss):
    ss.update(f_ym=("2017-06", "2018-02"), f_state=["SP"], f_cat=["auto"], f_status=["delivered"],
              page=state.PAGES[1])
    state.reset_filters()
    assert "f_ym" not in ss          # slider kembali ke value= awalnya
    assert ss["f_state"] == [] and ss["f_cat"] == [] and ss["f_status"] == []
    assert ss["page"] == state.PAGES[1]  # reset tidak berpindah halaman
