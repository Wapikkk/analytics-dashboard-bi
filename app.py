import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

from olist_bi.dashboard.main import run  # noqa: E402

run()
