import logging
from pathlib import Path

import pandas as pd

from olist_bi.config import RAW_DIR

log = logging.getLogger(__name__)

TS_COLS = ["order_purchase_timestamp", "order_approved_at", "order_delivered_carrier_date",
           "order_delivered_customer_date", "order_estimated_delivery_date"]


RAW_FILES = ("olist_customers_dataset", "olist_geolocation_dataset", "olist_order_items_dataset",
             "olist_order_payments_dataset", "olist_order_reviews_dataset", "olist_orders_dataset",
             "olist_products_dataset", "olist_sellers_dataset", "product_category_name_translation")


def missing_raw_files(raw_dir: Path = RAW_DIR) -> list[str]:
    """Nama berkas CSV mentah yang belum ada (kosong = siap menjalankan ETL)."""
    return [f"{n}.csv" for n in RAW_FILES if not (raw_dir / f"{n}.csv").exists()]


def _read(raw_dir: Path, name: str, **kw) -> pd.DataFrame:
    df = pd.read_csv(raw_dir / f"{name}.csv", **kw)
    log.info("extract %s: %s baris", name, f"{len(df):,}")
    return df


def extract_all(raw_dir: Path = RAW_DIR) -> dict[str, pd.DataFrame]:
    return {
        "customers": _read(raw_dir, "olist_customers_dataset"),
        "sellers": _read(raw_dir, "olist_sellers_dataset"),
        "geo": _read(raw_dir, "olist_geolocation_dataset"),
        "orders": _read(raw_dir, "olist_orders_dataset", parse_dates=TS_COLS),
        "items": _read(raw_dir, "olist_order_items_dataset", parse_dates=["shipping_limit_date"]),
        "payments": _read(raw_dir, "olist_order_payments_dataset"),
        "reviews": _read(raw_dir, "olist_order_reviews_dataset",
                         parse_dates=["review_creation_date", "review_answer_timestamp"]),
        "products": _read(raw_dir, "olist_products_dataset"),
        "trans": _read(raw_dir, "product_category_name_translation"),
    }
