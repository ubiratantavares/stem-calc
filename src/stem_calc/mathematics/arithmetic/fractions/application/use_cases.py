from stem_calc.core.ports import ResultPresenter
from stem_calc.core.results import CalculationResult
from stem_calc.mathematics.arithmetic.fractions.domain.fraction import Fraction
from stem_calc.mathematics.arithmetic.fractions.domain.operations import (
    FractionOperation,
)


class ExecuteFractionCalculation:
    """Caso de uso que orquestra operações sobre duas ou mais frações."""

    def __init__(self, presenter: ResultPresenter | None = None) -> None:
        self._presenter = presenter

    def execute(
        self,
        operation: FractionOperation,
        fractions: tuple[Fraction, ...],
        operation_name: str | None = None,
    ) -> CalculationResult[Fraction]:
        if len(fractions) < 2:
            raise ValueError("Informe pelo menos duas frações.")

        if not all(isinstance(f, Fraction) for f in fractions):
            raise TypeError("Todos os elementos devem ser instâncias de Fraction.")

        result = fractions[0]
        for fraction in fractions[1:]:
            result = operation.apply(result, fraction)

        calculation = CalculationResult(
            operation=operation_name or operation.name,
            operands=fractions,
            value=result,
            expression=f" {operation.symbol} ".join(str(f) for f in fractions),
        )

        if self._presenter is not None:
            self._presenter.present(calculation)

        return calculation
