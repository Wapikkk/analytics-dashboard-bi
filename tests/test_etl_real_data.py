import pandas as pd
import pytest

from olist_bi.config import RAW_DIR, STAR_DIR
from olist_bi.etl import run

TABLES = ["dim_customers", "dim_date", "dim_payments", "dim_products", "dim_sellers",
          "fact_order_items", "fact_orders"]
RAW_FILES = ["olist_customers_dataset", "olist_geolocation_dataset", "olist_order_items_dataset",
             "olist_order_payments_dataset", "olist_order_reviews_dataset", "olist_orders_dataset",
             "olist_products_dataset", "olist_sellers_dataset", "product_category_name_translation"]

pytestmark = [
    pytest.mark.integration,
    pytest.mark.skipif(not all((RAW_DIR / f"{n}.csv").exists() for n in RAW_FILES),
                       reason="CSV mentah Olist belum lengkap di data/raw"),
    pytest.mark.skipif(not all((STAR_DIR / f"{n}.csv").exists() for n in TABLES),
                       reason="data/star belum dibangun"),
]


@pytest.fixture(scope="module")
def rebuilt(tmp_path_factory):
    out = tmp_path_factory.mktemp("star_real")
    run(RAW_DIR, out)
    return out


@pytest.mark.parametrize("name", TABLES)
def test_rebuilt_table_matches_existing_star(rebuilt, name):
    expected = pd.read_csv(STAR_DIR / f"{name}.csv", low_memory=False)
    actual = pd.read_csv(rebuilt / f"{name}.csv", low_memory=False)
    assert list(actual.columns) == list(expected.columns)
    assert actual.shape == expected.shape
    assert actual.equals(expected)
