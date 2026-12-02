import numpy as np
import pandas as pd
import pytest

from olist_bi.kpi import KPI, rag, target_text
from olist_bi.kpi.metrics import cx_kpis, last_two, logistics_kpis, pct_change


@pytest.mark.parametrize("code,value,expected", [
    ("INT-01", 93.2, "green"), ("INT-01", 92, "green"), ("INT-01", 88, "yellow"), ("INT-01", 80, "red"),
    ("INT-02", 9, "green"), ("INT-02", 12.5, "yellow"), ("INT-02", 20, "red"),  # polaritas "min"
    ("FIN-01", -4.1, "red"), ("FIN-01", 0, "yellow"),
])
def test_rag_thresholds(code, value, expected):
    assert rag(code, value) == expected


def test_rag_missing_value():
    assert rag("CUS-01", np.nan) is None
    assert rag("CUS-01", None) is None


def test_target_text():
    assert target_text("INT-01") == "Target ≥ 92%"
    assert target_text("INT-02") == "Target ≤ 10 hari"


def test_all_kpis_have_consistent_thresholds():
    for code, k in KPI.items():
        assert k.polarity in {"max", "min"}, code
        # hijau harus lebih "baik" daripada kuning
        assert (k.green > k.yellow) if k.polarity == "max" else (k.green < k.yellow), code


def test_pct_change():
    assert pct_change(110, 100) == pytest.approx(10)
    assert np.isnan(pct_change(5, 0))
    assert np.isnan(pct_change(np.nan, 5))


def test_last_two():
    cur, prev, ref = last_two(pd.Series([1.0, 2.0, 4.0], index=["a", "b", "c"]))
    assert (cur, prev, ref) == (4.0, 2.0, "c")
    cur, prev, ref = last_two(pd.Series([3.0], index=["a"]))
    assert cur == 3.0 and np.isnan(prev)


def test_logistics_and_cx_kpis():
    fo = pd.DataFrame({"is_delivered": [1, 1, 1, 1, 0], "is_late": [0, 0, 0, 1, np.nan],
                       "lead_time_days": [10, 12, 14, 20, np.nan],
                       "review_score": [5, 5, 4, 1, 3], "has_comment": [1, 0, 0, 1, 0]})
    fi = pd.DataFrame({"is_delivered": [1, 1], "price": [100.0, 100.0], "freight_value": [10.0, 20.0]})
    lg = logistics_kpis(fo, fi)
    assert lg["otd"] == pytest.approx(75)
    assert lg["late_n"] == 1
    assert lg["lead"] == pytest.approx(14)
    assert lg["freight_ratio"] == pytest.approx(15)
    cx = cx_kpis(fo)
    # hanya pesanan delivered (skor 5, 5, 4, 1); ulasan pesanan non-delivered (skor 3) diabaikan
    assert cx["csat"] == pytest.approx(3.75)
    assert cx["five"] == pytest.approx(50)
    assert cx["detractor"] == pytest.approx(25)
    assert cx["n_reviews"] == 4


def _toy_model():
    fo = pd.DataFrame({
        "order_id": ["a", "b", "c", "d", "e"],
        "YearMonth": ["2018-01", "2018-01", "2018-02", "2018-02", "2018-02"],
        "is_delivered": [1, 0, 1, 1, 0],
        "customer_unique_id": ["u1", "u1", "u1", "u2", "u2"],
    })
    fi = pd.DataFrame({
        "order_id": ["a", "b", "c", "d", "e"],
        "YearMonth": ["2018-01", "2018-01", "2018-02", "2018-02", "2018-02"],
        "is_delivered": [1, 0, 1, 1, 0],
        "seller_id": ["s1", "s2", "s1", "s3", "s4"],
        "gross_value": [100.0, 999.0, 200.0, 100.0, 999.0],
    })
    pay = pd.DataFrame({"order_id": ["a", "b", "c", "d", "e"], "payment_value": [100.0, 999.0, 200.0, 100.0, 999.0]})
    return fo, fi, pay


def test_monthly_counts_only_delivered():
    from olist_bi.kpi.metrics import monthly
    g = monthly(*_toy_model()[:2])
    assert g.loc["2018-01"].tolist() == [100.0, 1, 1]
    assert g.loc["2018-02"].tolist() == [300.0, 2, 2]


def test_exec_kpis_single_definition():
    from olist_bi.kpi.metrics import exec_kpis
    e = exec_kpis(*_toy_model())
    assert e["orders"] == 3                       # a, c, d (bukan 5)
    assert e["gmv"] == pytest.approx(400)
    assert e["gmv_mom"] == pytest.approx(200)     # 100 -> 300
    assert e["orders_mom"] == pytest.approx(100)  # 1 -> 2
    assert e["seller_mom"] == pytest.approx(100)  # 1 -> 2
    assert e["aov"] == pytest.approx(400 / 3)
    assert e["repeat"] == pytest.approx(50)       # u1 punya 2 pesanan delivered, u2 hanya 1


def test_bundled_geojson_is_valid():
    import json

    from olist_bi.config import GEOJSON_PATH
    g = json.loads(GEOJSON_PATH.read_text(encoding="utf-8"))
    assert len(g["features"]) == 27
    assert {"SP", "RJ", "AL"} <= {f["properties"]["sigla"] for f in g["features"]}
