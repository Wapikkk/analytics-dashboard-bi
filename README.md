# Olist BI Dashboard (Streamlit)

Tugas Akhir Business Intelligence: Analisis Kinerja Bisnis & Operasional E-Commerce
(Brazilian E-Commerce Public Dataset by Olist).

## Struktur

```
.
├── app.py                      # streamlit run app.py
├── pyproject.toml              # dependency, configuration pytest & ruff
├── requirements.txt            # runtime dependecy
├── docs/
│   ├── etl_decisions.md        # ETL decision
│   └── kpi_definition.md       # KPI Definition Sheet & feature
├── data/
│   ├── raw/                    # Dataset folder
│   └── star/                   # ETL result
├── src/olist_bi/
│   ├── config.py               # path, analytics period, reference
│   ├── etl/                    # extract -> transform -> load -> pipeline
│   ├── kpi/                    # definitions (target & RAG), rag, metrics
│   ├── analytics/              # visual table: sales, logistics, customer
│   ├── data/                   # repository (load star schema), filters
│   └── dashboard/              # Streamlit Dashboard
│       ├── main.py             # routing page + header
│       ├── pages/              # executive, logistics, customer, drill_through
│       └── theme / components / state / sidebar / formatters / resources
└── tests/                      # pytest: KPI, RAG, ETL (data)
```

Arah dependensi satu arah: `dashboard → analytics → kpi / data → config`. Hanya paket
`dashboard` yang mengimpor Streamlit, sehingga seluruh logika KPI dan analitik bisa diuji tanpa UI.

## Cara menjalankan

```bash
pip install -e ".[dev]"          # pip install -r requirements.txt
python -m olist_bi.etl           # build star schema from data/raw
streamlit run app.py
pytest                           # running test
```

`python -m olist_bi.etl` menerima `--raw` dan `--out` untuk folder lain.
Jika `data/star/` sudah terisi, `streamlit run app.py` bisa langsung dijalankan.

### Pertama kali menjalankan (repo baru di-clone)

`data/raw` dan `data/star` tidak ikut git karena ukurannya besar (±120 MB dan ±90 MB). Langkahnya:

1. Unduh *Brazilian E-Commerce Public Dataset by Olist* (Kaggle), letakkan 9 berkas CSV di `data/raw/`
   (daftar berkas ada di [data/raw/README.md](data/raw/README.md)).
2. Jalankan `streamlit run app.py`. Jika layar **"Data belum siap"** muncul, klik **Bangun data sekarang**
   (±1 menit, hanya sekali), atau jalankan `python -m olist_bi.etl` dari terminal.

## Star schema

| Tabel | Grain | Isi utama |
|---|---|---|
| `fact_order_items` | 1 item pesanan | price, freight_value, gross_value, review_score, distance_km, lead_time_days, is_late, FK ke semua dimensi, DateKey |
| `fact_orders` | 1 pesanan | payment_value, review_score, has_comment, komentar ulasan, lead_time_days, delay_days, delay_band, is_late |
| `dim_customers` | customer_id | customer_unique_id, kode pos 5 digit, kota, state, region, lat/lng |
| `dim_sellers` | seller_id | kode pos, kota, state, region, lat/lng |
| `dim_products` | product_id | kategori (PT & EN), berat, dimensi |
| `dim_payments` | order_id + payment_sequential | payment_type, installments, installment_band, payment_value |
| `dim_date` | 1 hari | DateKey, Year, Quarter, MonthNumber, MonthName, WeekOfYear, DayOfWeek, DayName, IsWeekend, IsWeekday, InAnalysisPeriod |

Detail keputusan ETL: [docs/etl_decisions.md](docs/etl_decisions.md).
KPI, target, dan pemetaan fitur dashboard terhadap panduan: [docs/kpi_definition.md](docs/kpi_definition.md).
