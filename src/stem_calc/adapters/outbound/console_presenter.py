from stem_calc.core.results import CalculationResult


class ConsolePresenter:
    """Driven Adapter para saída formatada no terminal."""

    def present(self, calculation: CalculationResult[object]) -> str:
        if calculation.expression:
            output = f"{calculation.expression} = {calculation.value}"
        else:
            operands = ", ".join(str(item) for item in calculation.operands)
            output = f"{calculation.operation}({operands}) = {calculation.value}"
        print(output)
        return output
