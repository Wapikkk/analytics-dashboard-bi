from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = ROOT / "data" / "raw"
STAR_DIR = ROOT / "data" / "star"

# Tabel hasil ETL yang dibutuhkan dashboard
STAR_TABLES = ("fact_orders", "fact_order_items", "dim_customers", "dim_sellers", "dim_products",
               "dim_payments", "dim_date")

# Periode analisis valid
PERIOD_START, PERIOD_END = "2017-01-01", "2018-08-31"
PERIOD_DEFAULT = ("2017-01", "2018-08")

# Di bawah jumlah pesanan terkirim ini, persentase dan judul otomatis dianggap kurang andal
MIN_SAMPLE_ORDERS = 300

REGION = {
    "Norte": "AC AP AM PA RO RR TO",
    "Nordeste": "AL BA CE MA PB PE PI RN SE",
    "Centro-Oeste": "DF GO MT MS",
    "Sudeste": "ES MG RJ SP",
    "Sul": "PR RS SC",
}
STATE_REGION = {s: r for r, v in REGION.items() for s in v.split()}

BULAN = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli",
         "Agustus", "September", "Oktober", "November", "Desember"]
HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]

GEOJSON_PATH = Path(__file__).parent / "dashboard" / "assets" / "brazil-states.geojson"
GEOJSON_URL = ("https://raw.githubusercontent.com/codeforamerica/click_that_hood/"
               "master/public/data/brazil-states.geojson")
