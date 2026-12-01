import pandas as pd


def fmt_num(v, dec: int = 0) -> str:
    if pd.isna(v):
        return "–"
    return f"{v:,.{dec}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def fmt_brl(v) -> str:
    if pd.isna(v):
        return "–"
    if abs(v) >= 1e6:
        return f"R$ {fmt_num(v / 1e6, 2)} jt"
    return f"R$ {fmt_num(v, 2)}"
