import numpy as np
import pandas as pd


def state_logistics(fo: pd.DataFrame, fi: pd.DataFrame) -> pd.DataFrame:
    d = fo[fo.is_delivered == 1]
    g = fo.groupby("customer_state").agg(orders=("order_id", "nunique"))
    g = g.join(d.groupby("customer_state").agg(late_rate=("is_late", "mean"), lead=("lead_time_days", "mean"),
                                               csat=("review_score", "mean")))
    g["late_rate"] *= 100
    g = g.join(fi.groupby("customer_state").agg(avg_freight=("freight_value", "mean")))
    return g.reset_index()


def distance_bands(fi: pd.DataFrame):
    d = fi[(fi.is_delivered == 1) & fi.distance_km.notna()].drop_duplicates(["order_id", "seller_id"])
    bins = [-1, 100, 500, 1000, 2000, 5000]
    labels = ["<100 km", "100-500 km", "500-1.000 km", "1.000-2.000 km", ">2.000 km"]
    d = d.assign(band=pd.cut(d.distance_km, bins, labels=labels))
    g = d.groupby("band", observed=True).agg(orders=("order_id", "size"), lead=("lead_time_days", "mean"),
                                             late_rate=("is_late", "mean"))
    g["late_rate"] *= 100
    corr = d[["distance_km", "lead_time_days"]].corr().iloc[0, 1] if len(d) > 2 else np.nan
    return g.reset_index(), corr, d


def monthly_otd(fo: pd.DataFrame, min_orders: int = 30) -> pd.DataFrame:
    d = fo[fo.is_delivered == 1].groupby("YearMonth").agg(
        otd=("is_late", lambda s: (1 - s.mean()) * 100), n=("order_id", "size"))
    return d[d.n >= min_orders].reset_index()


def worst_sellers(fi: pd.DataFrame, min_orders: int = 50, n: int = 15) -> pd.DataFrame:
    d = fi[fi.is_delivered == 1].drop_duplicates(["order_id", "seller_id"])
    g = d.groupby(["seller_id", "seller_city", "seller_state"]).agg(
        orders=("order_id", "size"), late_rate=("is_late", "mean"), lead=("lead_time_days", "mean"),
        csat=("review_score", "mean"))
    g["late_rate"] *= 100
    return g[g.orders >= min_orders].sort_values("late_rate", ascending=False).head(n).reset_index()


def worst_routes(fi: pd.DataFrame, min_orders: int = 200, n: int = 15) -> pd.DataFrame:
    d = fi[fi.is_delivered == 1].drop_duplicates(["order_id", "seller_id"])
    d = d.assign(route=d.seller_state + " → " + d.customer_state)
    g = d.groupby("route").agg(orders=("order_id", "size"), late_rate=("is_late", "mean"),
                               lead=("lead_time_days", "mean"), distance=("distance_km", "median"))
    g["late_rate"] *= 100
    return g[g.orders >= min_orders].sort_values("late_rate", ascending=False).head(n).reset_index()
