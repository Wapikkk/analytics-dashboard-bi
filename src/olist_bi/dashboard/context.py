from dataclasses import dataclass

import pandas as pd

from olist_bi.config import PERIOD_DEFAULT


@dataclass(frozen=True)
class Options:
    year_months: list[str]
    states: list[str]
    categories: list[str]
    statuses: list[str]

    @property
    def default_range(self) -> tuple[str, str]:
        lo, hi = PERIOD_DEFAULT
        if lo in self.year_months and hi in self.year_months:
            return lo, hi
        return self.year_months[0], self.year_months[-1]

    @classmethod
    def from_model(cls, model: dict[str, pd.DataFrame]) -> "Options":
        return cls(
            year_months=sorted(model["fo"].YearMonth.dropna().unique()),
            states=sorted(model["fo"].customer_state.dropna().unique()),
            categories=sorted(model["fi"].category.dropna().unique()),
            statuses=sorted(model["fo"].order_status.dropna().unique()),
        )


@dataclass(frozen=True)
class PageContext:
    model: dict[str, pd.DataFrame]
    options: Options
    fo: pd.DataFrame
    fi: pd.DataFrame
    pay: pd.DataFrame
