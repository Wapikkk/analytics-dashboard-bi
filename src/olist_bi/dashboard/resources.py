import json
import urllib.request

import streamlit as st

from olist_bi.config import GEOJSON_PATH, GEOJSON_URL
from olist_bi.data.repository import load_star


@st.cache_data(show_spinner="Memuat star schema…")
def get_model():
    return load_star()


@st.cache_data(show_spinner=False)
def get_geojson():
    try:
        return json.loads(GEOJSON_PATH.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        pass
    try:
        with urllib.request.urlopen(GEOJSON_URL, timeout=8) as r:
            return json.load(r)
    except Exception:
        return None
