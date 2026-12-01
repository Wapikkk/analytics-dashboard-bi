import numpy as np
import pandas as pd
import pytest

from olist_bi.data.filters import apply_filters
from olist_bi.data.repository import load_star
from olist_bi.etl import run
from olist_bi.etl.transform import haversine, zip5
from synthetic import make_raw


def test_zip5_restores_leading_zeros():
    assert zip5(pd.Series([1046, 14409, "3"])).tolist() == ["01046", "14409", "00003"]


def test_haversine_known_distance():
    d = haversine(-23.55, -46.63, -22.91, -43.17)
    assert 340 < float(d) < 380
    assert float(haversine(-10, -50, -10, -50)) == pytest.approx(0)


@pytest.fixture(scope="module")
def star(tmp_path_factory):
    base = tmp_path_factory.mktemp("etl")
    make_raw(base / "raw")
    run(base / "raw", base / "star")
    return base / "star"


def test_star_tables_created(star):
    names = {p.stem for p in star.glob("*.csv")}
    assert names == {"fact_orders", "fact_order_items", "dim_customers", "dim_sellers", "dim_products",
                     "dim_payments", "dim_date"}


def test_one_review_per_order_and_grain(star):
    fo = pd.read_csv(star / "fact_orders.csv")
    assert fo.order_id.is_unique  # grain: 1 pesanan
    fi = pd.read_csv(star / "fact_order_items.csv")
    assert not fi.duplicated(["order_id", "order_item_id"]).any()  # grain: 1 item


def test_delivered_without_date_excluded_from_logistics(star):
    fo = pd.read_csv(star / "fact_orders.csv")
    bad = fo[(fo.order_status == "delivered") & fo.order_delivered_customer_date.isna()]
    assert len(bad) > 0 and (bad.is_delivered == 0).all() and bad.is_late.isna().all()


def test_lateness_flag_consistent(star):
    fo = pd.read_csv(star / "fact_orders.csv")
    d = fo[fo.is_delivered == 1]
    assert ((d.delay_days > 0).astype(float) == d.is_late).all()


def test_unknown_category_and_translation(star):
    dp = pd.read_csv(star / "dim_products.csv")
    assert dp.product_category_name_english.notna().all()
    assert "pc_gamer" in set(dp.product_category_name_english)


def test_not_defined_payments_removed(star):
    assert "not_defined" not in set(pd.read_csv(star / "dim_payments.csv").payment_type)


def test_load_star_and_filters(star):
    m = load_star(star)
    fo, fi, pay = apply_filters(m)
    assert len(fo) == len(m["fo"])
    fo2, fi2, pay2 = apply_filters(m, states=["SP"])
    assert set(fo2.customer_state) == {"SP"} and set(fi2.customer_state) == {"SP"}
    assert pay2.order_id.isin(fo2.order_id).all()
    fo3, _, _ = apply_filters(m, categories=["health_beauty"])
    assert not np.isnan(len(fo3))
