# Olist BI Dashboard (Streamlit)

Tugas Akhir Business Intelligence: Analisis Kinerja Bisnis & Operasional E-Commerce
(Brazilian E-Commerce Public Dataset by Olist).

## Struktur

```
.
├── app.py                      # entry point: streamlit run app.py
├── pyproject.toml              # dependensi, konfigurasi pytest & ruff
├── requirements.txt            # dependensi runtime (untuk deploy)
├── docs/
│   ├── etl_decisions.md        # keputusan ETL (bahan Bab 3)
│   └── kpi_definition.md       # KPI Definition Sheet & fitur vs panduan
├── data/
│   ├── raw/                    # taruh 9 CSV Olist di sini
│   └── star/                   # hasil ETL (fact_* dan dim_*)
├── src/olist_bi/
│   ├── config.py               # path, periode analisis, konstanta referensi
│   ├── etl/                    # extract -> transform -> load -> pipeline
│   ├── kpi/                    # definitions (target & RAG), rag, metrics (formula KPI)
│   ├── analytics/              # tabel untuk visual: sales, logistics, customer
│   ├── data/                   # repository (load star schema), filters (slicer global)
│   └── dashboard/              # lapisan Streamlit
│       ├── main.py             # routing halaman + header
│       ├── pages/              # executive, logistics, customer, drill_through
│       └── theme / components / state / sidebar / formatters / resources
└── tests/                      # pytest: KPI, RAG, ETL (data sintetis)
```

Arah dependensi satu arah: `dashboard → analytics → kpi / data → config`. Hanya paket
`dashboard` yang mengimpor Streamlit, sehingga seluruh logika KPI dan analitik bisa diuji tanpa UI.

## Cara menjalankan

```bash
pip install -e ".[dev]"          # atau: pip install -r requirements.txt
python -m olist_bi.etl           # (opsional) bangun ulang star schema dari data/raw
streamlit run app.py
pytest                           # jalankan tes
```

`python -m olist_bi.etl` menerima `--raw` dan `--out` untuk folder lain.
Jika `data/star/` sudah terisi, `streamlit run app.py` bisa langsung dijalankan.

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
