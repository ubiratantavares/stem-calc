import pytest

from stem_calc.mathematics.arithmetic.fractions import (
    AddOperation,
    DivideOperation,
    Fraction,
    MultiplyOperation,
    SubtractOperation,
)


def test_fraction_operations() -> None:
    f1, f2 = Fraction(1, 3), Fraction(2, 7)

    assert AddOperation().apply(f1, f2) == Fraction(13, 21)
    assert SubtractOperation().apply(f1, f2) == Fraction(1, 21)
    assert MultiplyOperation().apply(f1, f2) == Fraction(2, 21)
    assert DivideOperation().apply(f1, f2) == Fraction(7, 6)

    assert AddOperation.symbol == "+"
    assert SubtractOperation.symbol == "-"
    assert MultiplyOperation.symbol == "*"
    assert DivideOperation.symbol == "/"

    with pytest.raises(ZeroDivisionError):
        DivideOperation().apply(f1, Fraction(0, 1))
