import argparse
import sys
from collections.abc import Callable, Sequence

from stem_calc.adapters.outbound import ConsolePresenter
from stem_calc.mathematics.arithmetic.fractions import (
    AddOperation,
    DivideOperation,
    ExecuteFractionCalculation,
    Fraction,
    FractionOperation,
    MultiplyOperation,
    SubtractOperation,
)

_FRACTION_OPERATIONS: dict[str, Callable[[], FractionOperation]] = {
    "add": AddOperation,
    "sub": SubtractOperation,
    "mul": MultiplyOperation,
    "div": DivideOperation,
}


def _handle_fractions(args: argparse.Namespace) -> int:
    operation = _FRACTION_OPERATIONS[args.operation]()
    fractions = tuple(Fraction.from_str(raw) for raw in args.operands)
    use_case = ExecuteFractionCalculation(presenter=ConsolePresenter())
    use_case.execute(operation, fractions)
    return 0


def _register_math_commands(
    subparsers: argparse._SubParsersAction[argparse.ArgumentParser],
) -> None:
    math_parser = subparsers.add_parser("math", help="Cálculos de Matemática.")
    math_subparsers = math_parser.add_subparsers(
        dest="topic", required=True, metavar="TOPICO"
    )

    fractions_parser = math_subparsers.add_parser(
        "fractions", help="Operações com frações (ex.: 1/3 2/7)."
    )
    fractions_parser.add_argument(
        "operation",
        choices=tuple(_FRACTION_OPERATIONS),
        help="Operação aritmética entre frações.",
    )
    fractions_parser.add_argument(
        "operands",
        nargs="+",
        metavar="FRACAO",
        help=(
            "Duas ou mais frações nos formatos 'a/b', inteiro 'a', "
            "decimal '0.75', dízima '0.(3)' ou porcentagem '25%%'."
        ),
    )
    fractions_parser.set_defaults(handler=_handle_fractions)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="stem-calc",
        description=(
            "CLI modular para cálculos de Matemática, Física, Química e Computação."
        ),
    )
    subparsers = parser.add_subparsers(
        dest="discipline", required=True, metavar="DISCIPLINA"
    )
    _register_math_commands(subparsers)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    handler: Callable[[argparse.Namespace], int] = args.handler

    try:
        return handler(args)
    except (ValueError, ZeroDivisionError) as exc:
        print(f"Erro: {exc}", file=sys.stderr)
        return 1
