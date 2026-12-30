from typing import Protocol

from stem_calc.core.results import CalculationResult


class ResultPresenter(Protocol):
    """Driven Port genérico para formatação e exibição de resultados."""

    def present(self, calculation: CalculationResult[object]) -> str: ...
