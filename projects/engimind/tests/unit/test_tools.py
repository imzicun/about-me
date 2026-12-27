import pytest

from engimind.tools.circuits import voltage_divider
from engimind.tools.control import analyse_first_order_system


def test_voltage_divider_returns_expected_voltage():
    result = voltage_divider(12.0, 1000.0, 1000.0)
    assert result.outputs["voltage_out_v"] == pytest.approx(6.0)


def test_first_order_system_rejects_nonpositive_time_constant():
    with pytest.raises(ValueError):
        analyse_first_order_system(1.0, 0.0, 2.0)


def test_numeric_description_rejects_oversized_input():
    from engimind.tools.data_analysis import describe_numeric_data

    with pytest.raises(ValueError, match="limited to"):
        describe_numeric_data([1.0] * 100_001)
