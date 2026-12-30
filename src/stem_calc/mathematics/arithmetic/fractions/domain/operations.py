from abc import ABC, abstractmethod
from typing import ClassVar

from stem_calc.mathematics.arithmetic.fractions.domain.fraction import Fraction
from stem_calc.mathematics.arithmetic.integer_math import IntegerMath


class FractionOperation(ABC):
    """Contrato abstrato para operações binárias entre frações."""

    name: ClassVar[str]
    symbol: ClassVar[str]

    @abstractmethod
    def apply(self, left: Fraction, right: Fraction) -> Fraction:
        """Aplica a operação sobre duas frações."""


class _CommonDenominatorOperation(FractionOperation):
    @staticmethod
    def _align_numerators(left: Fraction, right: Fraction) -> tuple[int, int, int]:
        common_den = IntegerMath.lcm(left.denominator, right.denominator)
        left_num = (common_den // left.denominator) * left.numerator
        right_num = (common_den // right.denominator) * right.numerator
        return left_num, right_num, common_den


class AddOperation(_CommonDenominatorOperation):
    name: ClassVar[str] = "soma"
    symbol: ClassVar[str] = "+"

    def apply(self, left: Fraction, right: Fraction) -> Fraction:
        left_num, right_num, common_den = self._align_numerators(left, right)
        return Fraction(left_num + right_num, common_den)


class SubtractOperation(_CommonDenominatorOperation):
    name: ClassVar[str] = "subtração"
    symbol: ClassVar[str] = "-"

    def apply(self, left: Fraction, right: Fraction) -> Fraction:
        left_num, right_num, common_den = self._align_numerators(left, right)
        return Fraction(left_num - right_num, common_den)


class MultiplyOperation(FractionOperation):
    name: ClassVar[str] = "multiplicação"
    symbol: ClassVar[str] = "*"

    def apply(self, left: Fraction, right: Fraction) -> Fraction:
        return Fraction(
            left.numerator * right.numerator, left.denominator * right.denominator
        )


class DivideOperation(FractionOperation):
    name: ClassVar[str] = "divisão"
    symbol: ClassVar[str] = "/"

    def apply(self, left: Fraction, right: Fraction) -> Fraction:
        inverse = right.reciprocal()
        return Fraction(
            left.numerator * inverse.numerator,
            left.denominator * inverse.denominator,
        )
