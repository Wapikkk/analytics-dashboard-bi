import pandas as pd


def trend(fo: pd.DataFrame, fi: pd.DataFrame, level: str = "Bulan") -> pd.DataFrame:
    """Tren GMV & jumlah pesanan pada hierarki waktu Tahun -> Kuartal -> Bulan."""
    key = {"Tahun": ["Year"], "Kuartal": ["Year", "Quarter"], "Bulan": ["YearMonth"]}[level]
    d = fi[fi.is_delivered == 1]
    g = d.groupby(key).agg(gmv=("gross_value", "sum")).join(
        fo[fo.is_delivered == 1].groupby(key).agg(orders=("order_id", "nunique")),
        how="outer").fillna(0).reset_index()
    g["period"] = g[key].astype(str).agg(" ".join, axis=1)
    return g


def top_categories(fi: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    d = fi[fi.is_delivered == 1]
    g = d.groupby("category").agg(revenue=("price", "sum"), orders=("order_id", "nunique"),
                                  csat=("review_score", "mean")).sort_values("revenue", ascending=False)
    g["share"] = g.revenue / g.revenue.sum() * 100
    return g.head(n).reset_index()


def payment_mix(pay: pd.DataFrame) -> pd.DataFrame:
    g = pay.groupby("payment_type").agg(orders=("order_id", "nunique"), value=("payment_value", "sum"))
    g["share"] = g.orders / g.orders.sum() * 100
    return g.sort_values("orders", ascending=False).reset_index()


def installment_profile(pay: pd.DataFrame) -> pd.DataFrame:
    cc = pay[pay.payment_type == "credit_card"]
    order = ["1x (lunas)", "2-3x", "4-6x", "7-10x", ">10x"]
    g = cc.installment_band.value_counts(normalize=True).mul(100).reindex(order).fillna(0)
    return g.rename("share").reset_index().rename(columns={"index": "installment_band"})
