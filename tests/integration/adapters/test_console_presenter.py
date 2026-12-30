import pytest

from stem_calc.adapters.outbound import ConsolePresenter
from stem_calc.core import CalculationResult
from stem_calc.mathematics.arithmetic.fractions import Fraction


def test_console_presenter_with_expression(capsys: pytest.CaptureFixture[str]) -> None:
    presenter = ConsolePresenter()
    calculation = CalculationResult(
        operation="soma",
        operands=(Fraction(1, 3), Fraction(2, 7)),
        value=Fraction(13, 21),
        expression="1/3 + 2/7",
    )

    output = presenter.present(calculation)

    assert output == "1/3 + 2/7 = 13/21"
    assert capsys.readouterr().out == "1/3 + 2/7 = 13/21\n"


def test_console_presenter_without_expression(
    capsys: pytest.CaptureFixture[str],
) -> None:
    presenter = ConsolePresenter()
    calculation = CalculationResult(
        operation="mdc",
        operands=(12, 18),
        value=6,
    )

    output = presenter.present(calculation)

    assert output == "mdc(12, 18) = 6"
    assert capsys.readouterr().out == "mdc(12, 18) = 6\n"
