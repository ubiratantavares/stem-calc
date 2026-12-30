import pytest

from stem_calc.core import CalculationResult
from stem_calc.mathematics.arithmetic.fractions import (
    AddOperation,
    ExecuteFractionCalculation,
    Fraction,
    MultiplyOperation,
)


class _SpyPresenter:
    def __init__(self) -> None:
        self.calls: list[CalculationResult[object]] = []

    def present(self, calculation: CalculationResult[object]) -> str:
        self.calls.append(calculation)
        return f"{calculation.expression} = {calculation.value}"


def test_execute_fraction_calculation_with_presenter() -> None:
    presenter = _SpyPresenter()
    use_case = ExecuteFractionCalculation(presenter=presenter)

    f1, f2, f3 = Fraction(1, 3), Fraction(2, 7), Fraction(1, 2)

    result = use_case.execute(AddOperation(), (f1, f2))
    assert result == CalculationResult(
        operation="soma",
        operands=(f1, f2),
        value=Fraction(13, 21),
        expression="1/3 + 2/7",
    )
    assert presenter.calls == [result]

    chained = use_case.execute(AddOperation(), (f1, f2, f3), operation_name="Soma 3")
    assert chained.operation == "Soma 3"
    assert chained.value == Fraction(47, 42)
    assert chained.expression == "1/3 + 2/7 + 1/2"


def test_execute_fraction_calculation_without_presenter_and_errors() -> None:
    use_case = ExecuteFractionCalculation()
    f1, f2 = Fraction(1, 3), Fraction(2, 7)

    result = use_case.execute(MultiplyOperation(), (f1, f2))
    assert result.value == Fraction(2, 21)
    assert result.expression == "1/3 * 2/7"

    with pytest.raises(ValueError):
        use_case.execute(AddOperation(), (f1,))

    with pytest.raises(TypeError):
        use_case.execute(AddOperation(), (f1, "1/2"))  # type: ignore[arg-type]
