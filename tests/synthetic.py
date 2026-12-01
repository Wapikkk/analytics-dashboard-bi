from pathlib import Path

import numpy as np
import pandas as pd

STATES = ["SP", "RJ", "MG", "BA", "RS", "AL", "AM"]


def make_raw(raw_dir: Path, n_orders: int = 400, seed: int = 7) -> None:
    rng = np.random.default_rng(seed)
    raw_dir.mkdir(parents=True, exist_ok=True)

    # geolokasi: 30 kode pos
    zips = [1000 + i * 37 for i in range(30)]
    geo = pd.DataFrame({
        "geolocation_zip_code_prefix": np.repeat(zips, 3),
        "geolocation_lat": rng.uniform(-30, 0, 90),
        "geolocation_lng": rng.uniform(-70, -36, 90),
        "geolocation_city": "x", "geolocation_state": "SP",
    })
    geo.loc[:2, "geolocation_lat"] = 40.0  # di luar Brasil
    geo.to_csv(raw_dir / "olist_geolocation_dataset.csv", index=False)

    n_cust = 250
    cust = pd.DataFrame({
        "customer_id": [f"c{i}" for i in range(n_cust)],
        "customer_unique_id": [f"u{i % 200}" for i in range(n_cust)],  # sebagian pelanggan berulang
        "customer_zip_code_prefix": rng.choice(zips + [99999], n_cust),
        "customer_city": rng.choice(["sao  paulo", " rio", "belo horizonte"], n_cust),
        "customer_state": rng.choice(STATES, n_cust),
    })
    cust.to_csv(raw_dir / "olist_customers_dataset.csv", index=False)

    sel = pd.DataFrame({
        "seller_id": [f"s{i}" for i in range(15)],
        "seller_zip_code_prefix": rng.choice(zips, 15),
        "seller_city": rng.choice(["campinas", "curitiba"], 15),
        "seller_state": rng.choice(STATES, 15),
    })
    sel.to_csv(raw_dir / "olist_sellers_dataset.csv", index=False)

    cats = ["beleza_saude", "cama_mesa_banho", "pc_gamer", np.nan, "esporte_lazer"]
    prod = pd.DataFrame({
        "product_id": [f"p{i}" for i in range(40)],
        "product_category_name": rng.choice(cats, 40),
        "product_name_lenght": rng.integers(10, 60, 40),
        "product_description_lenght": rng.integers(50, 900, 40),
        "product_photos_qty": 1,
        "product_weight_g": np.where(rng.random(40) < .1, np.nan, rng.integers(100, 5000, 40)),
        "product_length_cm": rng.integers(10, 50, 40).astype(float),
        "product_height_cm": rng.integers(5, 30, 40).astype(float),
        "product_width_cm": rng.integers(5, 40, 40).astype(float),
    })
    prod.to_csv(raw_dir / "olist_products_dataset.csv", index=False)
    pd.DataFrame({"product_category_name": ["beleza_saude", "cama_mesa_banho", "esporte_lazer"],
                  "product_category_name_english": ["health_beauty", "bed_bath_table", "sports_leisure"]}
                 ).to_csv(raw_dir / "product_category_name_translation.csv", index=False)

    start = pd.Timestamp("2017-01-01")
    purchase = start + pd.to_timedelta(rng.integers(0, 600, n_orders), unit="D") + \
        pd.to_timedelta(rng.integers(0, 86400, n_orders), unit="s")
    est = purchase + pd.to_timedelta(rng.integers(8, 30, n_orders), unit="D")
    delivered = purchase + pd.to_timedelta(rng.integers(3, 40, n_orders), unit="D")
    status = rng.choice(["delivered", "delivered", "delivered", "canceled", "shipped"], n_orders)
    delivered = pd.Series(delivered).where(status == "delivered")
    delivered.iloc[:3] = pd.NaT  # 'delivered' tanpa tanggal terima
    orders = pd.DataFrame({
        "order_id": [f"o{i}" for i in range(n_orders)],
        "customer_id": rng.choice(cust.customer_id, n_orders),
        "order_status": status,
        "order_purchase_timestamp": purchase,
        "order_approved_at": purchase + pd.Timedelta(hours=2),
        "order_delivered_carrier_date": purchase + pd.Timedelta(days=2),
        "order_delivered_customer_date": delivered,
        "order_estimated_delivery_date": est,
    })
    orders.to_csv(raw_dir / "olist_orders_dataset.csv", index=False)

    rows = []
    for oid in orders.order_id:
        for k in range(1, rng.integers(1, 4) + 1):
            rows.append((oid, k, rng.choice(prod.product_id), rng.choice(sel.seller_id),
                         "2017-06-01 00:00:00", round(rng.uniform(10, 300), 2), round(rng.uniform(5, 40), 2)))
    pd.DataFrame(rows, columns=["order_id", "order_item_id", "product_id", "seller_id", "shipping_limit_date",
                                "price", "freight_value"]).to_csv(raw_dir / "olist_order_items_dataset.csv",
                                                                  index=False)

    pay = pd.DataFrame({
        "order_id": orders.order_id, "payment_sequential": 1,
        "payment_type": rng.choice(["credit_card", "boleto", "voucher", "not_defined"], n_orders,
                                   p=[.7, .2, .09, .01]),
        "payment_installments": rng.integers(1, 13, n_orders),
        "payment_value": rng.uniform(20, 500, n_orders).round(2),
    })
    pay.to_csv(raw_dir / "olist_order_payments_dataset.csv", index=False)

    ans = pd.Series(purchase + pd.to_timedelta(rng.integers(5, 50, n_orders), unit="D"))
    rev = pd.DataFrame({
        "review_id": [f"r{i}" for i in range(n_orders)], "order_id": orders.order_id,
        "review_score": rng.integers(1, 6, n_orders),
        "review_comment_title": np.where(rng.random(n_orders) < .2, "ok", None),
        "review_comment_message": np.where(rng.random(n_orders) < .4, "bom", None),
        "review_creation_date": ans.dt.normalize(), "review_answer_timestamp": ans,
    })
    dup = rev.iloc[:10].assign(review_id=lambda d: d.review_id + "b", review_score=1,
                               review_answer_timestamp=lambda d: d.review_answer_timestamp + pd.Timedelta(days=1))
    pd.concat([rev, dup]).to_csv(raw_dir / "olist_order_reviews_dataset.csv", index=False)
