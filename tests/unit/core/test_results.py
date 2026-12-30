import pytest

from stem_calc.core import CalculationResult


def test_calculation_result_is_immutable() -> None:
    result = CalculationResult(
        operation="soma",
        operands=(1, 2),
        value=3,
        expression="1 + 2",
    )

    assert result.operation == "soma"
    assert result.operands == (1, 2)
    assert result.value == 3
    assert result.expression == "1 + 2"

    with pytest.raises(AttributeError):
        result.value = 4  # type: ignore[misc]


def test_calculation_result_expression_defaults_to_none() -> None:
    result = CalculationResult(operation="soma", operands=(1, 2), value=3)
    assert result.expression is None
