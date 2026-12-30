from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class CalculationResult[T]:
    """Resultado imutável e padronizado de um cálculo STEM."""

    operation: str
    operands: tuple[object, ...]
    value: T
    expression: str | None = None
