import numpy as np
import pandas as pd


def pct_change(cur, prev) -> float:
    if prev in (0, None) or pd.isna(prev) or pd.isna(cur):
        return np.nan
    return (cur - prev) / prev * 100


def monthly(fo: pd.DataFrame, fi: pd.DataFrame) -> pd.DataFrame:
    d = fi[fi.is_delivered == 1]
    g = d.groupby("YearMonth").agg(gmv=("gross_value", "sum"), sellers=("seller_id", "nunique"))
    g["orders"] = fo[fo.is_delivered == 1].groupby("YearMonth").order_id.nunique()
    return g[["gmv", "orders", "sellers"]].sort_index().fillna(0)


def last_two(series: pd.Series):
    s = series.dropna()
    if len(s) < 2:
        return (s.iloc[-1] if len(s) else np.nan), np.nan, (s.index[-1] if len(s) else None)
    return s.iloc[-1], s.iloc[-2], s.index[-1]


def exec_kpis(fo: pd.DataFrame, fi: pd.DataFrame, pay: pd.DataFrame) -> dict:
    m = monthly(fo, fi)
    gmv_cur, gmv_prev, ref = last_two(m.gmv)
    ord_cur, ord_prev, _ = last_two(m.orders)
    sel_cur, sel_prev, _ = last_two(m.sellers)
    dfo = fo[fo.is_delivered == 1]
    dpay = pay[pay.order_id.isin(dfo.order_id)]
    aov = dpay.payment_value.sum() / dpay.order_id.nunique() if len(dpay) else np.nan
    cnt = dfo.groupby("customer_unique_id").order_id.nunique()
    return dict(
        ref_month=ref,
        gmv=fi.loc[fi.is_delivered == 1, "gross_value"].sum(),
        gmv_mom=pct_change(gmv_cur, gmv_prev),
        orders=dfo.order_id.nunique(),
        orders_mom=pct_change(ord_cur, ord_prev),
        aov=aov,
        repeat=(cnt > 1).mean() * 100 if len(cnt) else np.nan,
        seller_mom=pct_change(sel_cur, sel_prev),
    )


def logistics_kpis(fo: pd.DataFrame, fi: pd.DataFrame) -> dict:
    d = fo[fo.is_delivered == 1]
    di = fi[fi.is_delivered == 1]
    return dict(
        otd=(1 - d.is_late.mean()) * 100 if len(d) else np.nan,
        lead=d.lead_time_days.mean(),
        late_n=int(d.is_late.sum()),
        late_rate=d.is_late.mean() * 100 if len(d) else np.nan,
        freight_ratio=di.freight_value.sum() / di.price.sum() * 100 if di.price.sum() else np.nan,
    )


def cx_kpis(fo: pd.DataFrame) -> dict:
    r = fo[fo.is_delivered == 1].dropna(subset=["review_score"])
    return dict(
        csat=r.review_score.mean(),
        five=(r.review_score == 5).mean() * 100 if len(r) else np.nan,
        detractor=(r.review_score <= 2).mean() * 100 if len(r) else np.nan,
        response=r.has_comment.mean() * 100 if len(r) else np.nan,
        n_reviews=len(r),
    )
