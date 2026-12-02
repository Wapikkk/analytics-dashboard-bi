import pytest

from olist_bi.config import MIN_SAMPLE_ORDERS
from olist_bi.dashboard.components import is_small_sample


@pytest.mark.parametrize("n,expected", [
    (0, False),                      # tanpa data ditangani peringatan "Tidak ada data", bukan sampel kecil
    (1, True),
    (MIN_SAMPLE_ORDERS - 1, True),
    (MIN_SAMPLE_ORDERS, False),
    (50_000, False),
])
def test_is_small_sample_boundaries(n, expected):
    assert is_small_sample(n) is expected
