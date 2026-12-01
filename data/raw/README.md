# data/raw

Letakkan 9 file CSV Olist (Kaggle: *Brazilian E-Commerce Public Dataset by Olist*) di folder ini:

- olist_customers_dataset.csv
- olist_geolocation_dataset.csv
- olist_order_items_dataset.csv
- olist_order_payments_dataset.csv
- olist_order_reviews_dataset.csv
- olist_orders_dataset.csv
- olist_products_dataset.csv
- olist_sellers_dataset.csv
- product_category_name_translation.csv

Lalu jalankan `python -m olist_bi.etl` untuk membangun star schema di `data/star/`.
