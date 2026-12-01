import logging
from pathlib import Path

import pandas as pd

from olist_bi.config import STAR_DIR

log = logging.getLogger(__name__)


def load_all(tables: dict[str, pd.DataFrame], out_dir: Path = STAR_DIR) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    for name, df in tables.items():
        df.to_csv(out_dir / f"{name}.csv", index=False)
        log.info("load %s: %s baris x %s kolom", name, f"{len(df):,}", df.shape[1])
