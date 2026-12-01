import argparse
import logging
from pathlib import Path

from olist_bi.config import RAW_DIR, STAR_DIR

from .extract import extract_all
from .load import load_all
from .transform import transform_all


def run(raw_dir: Path = RAW_DIR, out_dir: Path = STAR_DIR) -> None:
    tables = transform_all(extract_all(raw_dir))
    load_all(tables, out_dir)
    logging.getLogger(__name__).info("selesai.")


def main(argv=None) -> None:
    p = argparse.ArgumentParser(description="ETL Olist -> star schema")
    p.add_argument("--raw", type=Path, default=RAW_DIR, help="folder CSV mentah")
    p.add_argument("--out", type=Path, default=STAR_DIR, help="folder keluaran star schema")
    args = p.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="[ETL] %(message)s")
    run(args.raw, args.out)


if __name__ == "__main__":
    main()
