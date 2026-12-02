import numpy as np
import pandas as pd

DELAY_ORDER = ["Tepat waktu", "Telat 1-3 hari", "Telat 4-7 hari", "Telat 8-14 hari", "Telat >14 hari"]


def review_by_delay(fo: pd.DataFrame) -> pd.DataFrame:
    d = fo[(fo.is_delivered == 1) & fo.review_score.notna()]
    g = d.groupby("delay_band").agg(csat=("review_score", "mean"), orders=("order_id", "size"))
    return g.reindex([x for x in DELAY_ORDER if x in g.index]).reset_index()


def score_dist_ontime_late(fo: pd.DataFrame):
    d = fo[(fo.is_delivered == 1) & fo.review_score.notna()].copy()
    d["group"] = np.where(d.is_late == 1, "Terlambat", "Tepat waktu")
    g = d.groupby(["group", "review_score"]).size().rename("n").reset_index()
    g["share"] = g.n / g.groupby("group").n.transform("sum") * 100
    means = d.groupby("group").review_score.mean()
    return g, means


def worst_categories(fo: pd.DataFrame, fi: pd.DataFrame, min_reviews: int = 100, n: int = 10) -> pd.DataFrame:
    d = fi[fi.is_delivered == 1].drop_duplicates(["order_id", "category"]).dropna(subset=["review_score"])
    g = d.groupby("category").agg(reviews=("order_id", "size"), csat=("review_score", "mean"),
                                  detractor=("review_score", lambda s: (s <= 2).mean() * 100))
    return g[g.reviews >= min_reviews].sort_values("csat").head(n).reset_index()
