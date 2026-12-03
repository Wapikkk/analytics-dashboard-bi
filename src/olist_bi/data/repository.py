from pathlib import Path

import pandas as pd

from olist_bi.config import STAR_DIR, STAR_TABLES

TS_COLS = ["order_purchase_timestamp", "order_approved_at", "order_delivered_carrier_date",
           "order_delivered_customer_date", "order_estimated_delivery_date"]


def missing_star_tables(star_dir: Path = STAR_DIR) -> list[str]:
    """Nama tabel star schema yang belum ada di folder (kosong = siap dipakai)."""
    return [t for t in STAR_TABLES if not (star_dir / f"{t}.csv").exists()]


def load_star(star_dir: Path = STAR_DIR) -> dict[str, pd.DataFrame]:
    fo = pd.read_csv(star_dir / "fact_orders.csv", parse_dates=TS_COLS + ["review_creation_date"])
    fi = pd.read_csv(star_dir / "fact_order_items.csv", parse_dates=TS_COLS)
    dc = pd.read_csv(star_dir / "dim_customers.csv", dtype={"customer_zip_code_prefix": str})
    ds = pd.read_csv(star_dir / "dim_sellers.csv", dtype={"seller_zip_code_prefix": str})
    dp = pd.read_csv(star_dir / "dim_products.csv")
    dpay = pd.read_csv(star_dir / "dim_payments.csv")
    dd = pd.read_csv(star_dir / "dim_date.csv")

    cal = dd[["DateKey", "Year", "Quarter", "MonthNumber", "YearMonth"]]
    cust = dc[["customer_id", "customer_state", "customer_city", "customer_region"]]
    fo = fo.merge(cal, on="DateKey", how="left").merge(cust, on="customer_id", how="left")
    fi = (fi.merge(cal, on="DateKey", how="left").merge(cust, on="customer_id", how="left")
          .merge(dp[["product_id", "product_category_name_english"]], on="product_id", how="left")
          .merge(ds[["seller_id", "seller_city", "seller_state"]], on="seller_id", how="left")
          .rename(columns={"product_category_name_english": "category"}))
    return dict(fo=fo, fi=fi, dc=dc, ds=ds, dp=dp, dpay=dpay, dd=dd)
