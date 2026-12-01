import logging

import numpy as np
import pandas as pd

from olist_bi.config import BULAN, HARI, PERIOD_END, PERIOD_START, STATE_REGION

from .extract import TS_COLS

log = logging.getLogger(__name__)

EXTRA_TRANSLATION = pd.DataFrame({
    "product_category_name": ["pc_gamer", "portateis_cozinha_e_preparadores_de_alimentos"],
    "product_category_name_english": ["pc_gamer", "kitchen_food_preparation_portables"],
})
BRAZIL_LAT, BRAZIL_LNG = (-33.75, 5.27), (-73.99, -34.79)


def zip5(s: pd.Series) -> pd.Series:
    return s.astype(str).str.strip().str.zfill(5)


def clean_city(s: pd.Series) -> pd.Series:
    return s.astype(str).str.strip().str.replace(r"\s+", " ", regex=True).str.title()


def haversine(lat1, lng1, lat2, lng2):
    lat1, lng1, lat2, lng2 = map(np.radians, [lat1, lng1, lat2, lng2])
    a = np.sin((lat2 - lat1) / 2) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin((lng2 - lng1) / 2) ** 2
    return 6371 * 2 * np.arcsin(np.sqrt(a))

def build_geo_zip(geo: pd.DataFrame) -> pd.DataFrame:
    geo = geo.assign(zip=zip5(geo.geolocation_zip_code_prefix))
    in_br = geo.geolocation_lat.between(*BRAZIL_LAT) & geo.geolocation_lng.between(*BRAZIL_LNG)
    log.info("geolocation: buang %s titik di luar Brasil", (~in_br).sum())
    geo_zip = (geo[in_br].groupby("zip")[["geolocation_lat", "geolocation_lng"]].median()
               .rename(columns={"geolocation_lat": "lat", "geolocation_lng": "lng"}))
    log.info("geolocation: %s kode pos unik", f"{len(geo_zip):,}")
    return geo_zip


def build_dim_customers(customers: pd.DataFrame, geo_zip: pd.DataFrame) -> pd.DataFrame:
    return customers.assign(
        customer_zip_code_prefix=zip5(customers.customer_zip_code_prefix),
        customer_city=clean_city(customers.customer_city),
        customer_region=customers.customer_state.map(STATE_REGION),
    ).join(geo_zip, on="customer_zip_code_prefix").rename(columns={"lat": "customer_lat", "lng": "customer_lng"})


def build_dim_sellers(sellers: pd.DataFrame, geo_zip: pd.DataFrame) -> pd.DataFrame:
    return sellers.assign(
        seller_zip_code_prefix=zip5(sellers.seller_zip_code_prefix),
        seller_city=clean_city(sellers.seller_city),
        seller_region=sellers.seller_state.map(STATE_REGION),
    ).join(geo_zip, on="seller_zip_code_prefix").rename(columns={"lat": "seller_lat", "lng": "seller_lng"})


def build_dim_products(products: pd.DataFrame, trans: pd.DataFrame) -> pd.DataFrame:
    trans_all = pd.concat([trans, EXTRA_TRANSLATION]).drop_duplicates("product_category_name")
    dim = products.merge(trans_all, on="product_category_name", how="left")
    log.info("products: %s tanpa kategori -> 'unknown'", dim.product_category_name.isna().sum())
    dim["product_category_name"] = dim.product_category_name.fillna("unknown")
    dim["product_category_name_english"] = dim.product_category_name_english.fillna("unknown")
    dim = dim.rename(columns={  # perbaiki typo nama kolom asli
        "product_name_lenght": "product_name_length",
        "product_description_lenght": "product_description_length",
    })
    for c in ["product_weight_g", "product_length_cm", "product_height_cm", "product_width_cm"]:
        dim[c] = dim[c].fillna(dim[c].median())
    return dim


def build_dim_payments(payments: pd.DataFrame) -> pd.DataFrame:
    dim = payments[payments.payment_type != "not_defined"].copy()
    dim["installment_band"] = pd.cut(
        dim.payment_installments, [-1, 1, 3, 6, 10, 99],
        labels=["1x (lunas)", "2-3x", "4-6x", "7-10x", ">10x"]).astype(str)
    return dim


def build_dim_date(orders: pd.DataFrame) -> pd.DataFrame:
    d = pd.date_range(orders.order_purchase_timestamp.min().normalize(),
                      orders.order_purchase_timestamp.max().normalize(), freq="D")
    dim = pd.DataFrame({
        "DateKey": d.strftime("%Y%m%d").astype(int),
        "Date": d.date,
        "Year": d.year,
        "Quarter": "Q" + d.quarter.astype(str),
        "MonthNumber": d.month,
        "MonthName": [BULAN[m - 1] for m in d.month],
        "YearMonth": d.strftime("%Y-%m"),
        "WeekOfYear": d.isocalendar().week.values,
        "DayOfWeek": d.dayofweek + 1,
        "DayName": [HARI[i] for i in d.dayofweek],
        "IsWeekend": (d.dayofweek >= 5).astype(int),
    })
    dim["IsWeekday"] = 1 - dim.IsWeekend
    dim["InAnalysisPeriod"] = ((d >= PERIOD_START) & (d <= PERIOD_END)).astype(int)
    return dim


def dedupe_reviews(reviews: pd.DataFrame) -> pd.DataFrame:
    rev = reviews.sort_values("review_answer_timestamp").drop_duplicates("order_id", keep="last")
    log.info("reviews: buang %s ulasan duplikat per order", len(reviews) - len(rev))
    return rev.assign(has_comment=rev.review_comment_message.notna().astype(int))


def prepare_orders(orders: pd.DataFrame) -> pd.DataFrame:
    o = orders.copy()
    o["DateKey"] = o.order_purchase_timestamp.dt.strftime("%Y%m%d").astype(int)
    o["is_delivered"] = ((o.order_status == "delivered") & o.order_delivered_customer_date.notna()).astype(int)
    log.info("orders: %s pesanan 'delivered' tanpa tanggal terima -> dikeluarkan dari KPI logistik",
             ((o.order_status == "delivered") & o.order_delivered_customer_date.isna()).sum())
    deliv = o.is_delivered == 1
    o["lead_time_days"] = np.where(
        deliv, (o.order_delivered_customer_date - o.order_purchase_timestamp).dt.total_seconds() / 86400, np.nan)
    delivered_day = o.order_delivered_customer_date.dt.normalize()
    estimated_day = o.order_estimated_delivery_date.dt.normalize()
    o["delay_days"] = np.where(deliv, (delivered_day - estimated_day).dt.days, np.nan)
    o["is_late"] = np.where(deliv, (o.delay_days > 0).astype(float), np.nan)
    o["delay_band"] = pd.cut(o.delay_days, [-999, 0, 3, 7, 14, 999],
                             labels=["Tepat waktu", "Telat 1-3 hari", "Telat 4-7 hari",
                                     "Telat 8-14 hari", "Telat >14 hari"]).astype(str).replace("nan", np.nan)
    return o


def build_fact_orders(o: pd.DataFrame, customers: pd.DataFrame, payments: pd.DataFrame,
                      items: pd.DataFrame, rev: pd.DataFrame) -> pd.DataFrame:
    pay_order = payments.groupby("order_id").payment_value.sum().rename("payment_value")
    item_order = items.groupby("order_id").agg(n_items=("order_item_id", "size"), price=("price", "sum"),
                                               freight_value=("freight_value", "sum"))
    return (o.merge(customers[["customer_id", "customer_unique_id"]], on="customer_id", how="left")
            .join(pay_order, on="order_id").join(item_order, on="order_id")
            .merge(rev[["order_id", "review_id", "review_score", "has_comment", "review_creation_date",
                        "review_comment_title", "review_comment_message"]], on="order_id", how="left"))


def build_fact_order_items(items: pd.DataFrame, o: pd.DataFrame, rev: pd.DataFrame,
                           dim_customers: pd.DataFrame, dim_sellers: pd.DataFrame) -> pd.DataFrame:
    fi = (items.merge(o[["order_id", "customer_id", "DateKey", "order_status", "is_delivered",
                         "lead_time_days", "delay_days", "is_late"] + TS_COLS], on="order_id", how="left")
          .merge(rev[["order_id", "review_score"]], on="order_id", how="left"))
    fi = (fi.merge(dim_customers[["customer_id", "customer_lat", "customer_lng"]], on="customer_id", how="left")
          .merge(dim_sellers[["seller_id", "seller_lat", "seller_lng"]], on="seller_id", how="left"))
    fi["distance_km"] = haversine(fi.seller_lat, fi.seller_lng, fi.customer_lat, fi.customer_lng).round(1)
    log.info("order_items: %s item tanpa koordinat (kode pos tidak ada di geolocation)", fi.distance_km.isna().sum())
    fi = fi.drop(columns=["customer_lat", "customer_lng", "seller_lat", "seller_lng"])
    fi["gross_value"] = fi.price + fi.freight_value
    return fi


def transform_all(raw: dict[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:
    geo_zip = build_geo_zip(raw["geo"])
    dim_customers = build_dim_customers(raw["customers"], geo_zip)
    dim_sellers = build_dim_sellers(raw["sellers"], geo_zip)
    dim_products = build_dim_products(raw["products"], raw["trans"])
    dim_payments = build_dim_payments(raw["payments"])
    rev = dedupe_reviews(raw["reviews"])
    dim_date = build_dim_date(raw["orders"])

    o = prepare_orders(raw["orders"])
    fact_orders = build_fact_orders(o, raw["customers"], raw["payments"], raw["items"], rev)
    fact_order_items = build_fact_order_items(raw["items"], o, rev, dim_customers, dim_sellers)

    return {
        "fact_order_items": fact_order_items, "fact_orders": fact_orders, "dim_customers": dim_customers,
        "dim_sellers": dim_sellers, "dim_products": dim_products, "dim_payments": dim_payments,
        "dim_date": dim_date,
    }
