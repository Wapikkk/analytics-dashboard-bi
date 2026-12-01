from dataclasses import dataclass

import pandas as pd


@dataclass(frozen=True)
class Options:
    year_months: list[str]
    states: list[str]
    categories: list[str]
    statuses: list[str]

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
