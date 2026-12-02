import streamlit as st

PAGES = ["1 · Executive & Sales", "2 · Logistics & Delivery", "3 · Customer Experience", "4 · Drill-Through Profil"]

DEFAULTS = {"f_state": [], "f_cat": [], "f_status": [], "page": PAGES[0],
            "drill_type": "Negara bagian", "drill_value": None}


def init_state() -> None:
    for k, v in DEFAULTS.items():
        st.session_state.setdefault(k, v)


def reset_filters() -> None:
    st.session_state.pop("f_ym", None)  # slider kembali ke `value=` awalnya
    for k in ["f_state", "f_cat", "f_status"]:
        st.session_state[k] = DEFAULTS[k]


def _points(key: str) -> list:
    ev = st.session_state.get(key)
    try:
        return ev["selection"]["points"]
    except (KeyError, TypeError):
        return []


def on_select_category(key: str) -> None:
    pts = _points(key)
    if pts:
        st.session_state.f_cat = [pts[0]["customdata"][0]]


def on_select_state() -> None:
    pts = _points("map_sel")
    if pts:
        p = pts[0]
        st.session_state.f_state = [p.get("location") or p["customdata"][0]]


def go_drill(dtype: str, value) -> None:
    st.session_state.drill_type = dtype
    st.session_state.drill_value = value
    st.session_state.page = PAGES[3]


def on_select_seller() -> None:
    ev = st.session_state.get("seller_tbl")
    rows = ev["selection"]["rows"] if ev else []
    if rows:
        go_drill("Seller", st.session_state["_seller_ids"][rows[0]])
