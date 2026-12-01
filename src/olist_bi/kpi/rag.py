import numpy as np

from .definitions import KPI


def rag(code: str, value) -> str | None:
    if value is None or (isinstance(value, float) and np.isnan(value)):
        return None
    k = KPI[code]
    if k.polarity == "max":
        return "green" if value >= k.green else "yellow" if value >= k.yellow else "red"
    return "green" if value <= k.green else "yellow" if value <= k.yellow else "red"


def target_text(code: str) -> str:
    k = KPI[code]
    op = "≥" if k.polarity == "max" else "≤"
    return f"Target {op} {k.green:g} {k.unit}".replace(" %", "%")
