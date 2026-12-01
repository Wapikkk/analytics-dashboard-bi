from dataclasses import dataclass


@dataclass(frozen=True)
class KPIDef:
    name: str
    persp: str
    unit: str
    polarity: str  # "max" | "min"
    green: float
    yellow: float
    source: str


KPI: dict[str, KPIDef] = {
    "FIN-01": KPIDef("GMV Growth (MoM)", "Finansial", "%", "max", 10, 0, "panduan"),
    "FIN-02": KPIDef("Average Order Value", "Finansial", "BRL", "max", 160, 140, "panduan"),
    "CUS-01": KPIDef("CSAT (rata-rata skor ulasan)", "Pelanggan", "skor", "max", 4.2, 3.8, "panduan"),
    "CUS-02": KPIDef("Repeat Order Rate", "Pelanggan", "%", "max", 5, 3, "panduan"),
    "INT-01": KPIDef("On-Time Delivery Rate", "Proses Bisnis Internal", "%", "max", 92, 85, "panduan"),
    "INT-02": KPIDef("Average Delivery Lead Time", "Proses Bisnis Internal", "hari", "min", 10, 14, "panduan"),
    "LRN-01": KPIDef("Active Seller Growth (MoM)", "Pembelajaran & Pertumbuhan", "%", "max", 5, 0, "panduan"),
    "SUP-ORD": KPIDef("Pertumbuhan Volume Pesanan (MoM)", "Finansial", "%", "max", 10, 0, "asumsi"),
    "SUP-LATE": KPIDef("Late Delivery Rate", "Proses Bisnis Internal", "%", "min", 8, 15,
                       "asumsi (cermin INT-01)"),
    "SUP-FRT": KPIDef("Rasio Ongkir / Nilai Barang", "Proses Bisnis Internal", "%", "min", 15, 20, "asumsi"),
    "SUP-5S": KPIDef("Persentase Ulasan Bintang 5", "Pelanggan", "%", "max", 60, 50, "asumsi"),
    "SUP-DET": KPIDef("Persentase Detractors (bintang 1-2)", "Pelanggan", "%", "min", 10, 15, "asumsi"),
    "SUP-RESP": KPIDef("Review Response Rate (ulasan berkomentar)", "Pelanggan", "%", "max", 50, 40, "asumsi"),
}

OTD_TARGET = KPI["INT-01"].green
CSAT_TARGET = KPI["CUS-01"].green
