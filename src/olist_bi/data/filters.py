import pandas as pd


def apply_filters(m: dict[str, pd.DataFrame], ym_range=None, states=None, categories=None, statuses=None):
    fo, fi = m["fo"], m["fi"]
    if ym_range:
        fo = fo[fo.YearMonth.between(*ym_range)]
        fi = fi[fi.YearMonth.between(*ym_range)]
    if states:
        fo = fo[fo.customer_state.isin(states)]
        fi = fi[fi.customer_state.isin(states)]
    if statuses:
        fo = fo[fo.order_status.isin(statuses)]
        fi = fi[fi.order_status.isin(statuses)]
    if categories:
        fi = fi[fi.category.isin(categories)]
        fo = fo[fo.order_id.isin(fi.order_id)]
    pay = m["dpay"][m["dpay"].order_id.isin(fo.order_id)]
    return fo, fi, pay
