import math
import re
from decimal import Decimal, InvalidOperation

from stem_calc.mathematics.arithmetic.integer_math import IntegerMath

_REPEATING_DECIMAL_RE = re.compile(r"^([+-]?)(\d+)(?:\.(\d*)(?:\((\d+)\))?)?$")


class Fraction:
    """Value Object imutável que representa uma fração matemática."""

    __slots__ = ("_numerator", "_denominator")

    _numerator: int
    _denominator: int

    def __init__(self, numerator: int, denominator: int = 1) -> None:
        self._validate_int(numerator, "Numerador")
        self._validate_int(denominator, "Denominador")
        if denominator == 0:
            raise ValueError("O denominador não pode ser zero.")

        if denominator < 0:
            numerator, denominator = -numerator, -denominator

        divisor = IntegerMath.gcd(numerator, denominator)

        object.__setattr__(self, "_numerator", numerator // divisor)
        object.__setattr__(self, "_denominator", denominator // divisor)

    def __setattr__(self, name: str, value: object) -> None:
        raise AttributeError("Fraction é imutável.")

    def __delattr__(self, name: str) -> None:
        raise AttributeError("Fraction é imutável.")

    @classmethod
    def from_str(cls, raw: str) -> Fraction:
        """Constrói uma fração a partir de texto ('a/b', 'a', decimal, dízima, '%')."""
        text = raw.strip()
        if not text:
            raise ValueError("A representação da fração não pode estar vazia.")

        if "/" in text:
            parts = text.split("/")
            if len(parts) == 2:
                try:
                    return cls(int(parts[0]), int(parts[1]))
                except ValueError as exc:
                    raise ValueError(f"Fração inválida: '{raw}'.") from exc
            raise ValueError(f"Fração inválida: '{raw}'. Use o formato 'a/b' ou 'a'.")

        if text.endswith("%"):
            return cls.from_percentage(text)

        if "(" in text or ")" in text:
            return cls.from_repeating_decimal(text)

        if "." in text:
            return cls.from_decimal(text)

        try:
            return cls(int(text))
        except ValueError as exc:
            raise ValueError(f"Fração inválida: '{raw}'.") from exc

    @classmethod
    def from_decimal(cls, value: str | Decimal | int | float) -> Fraction:
        """Constrói uma fração a partir de um decimal exato.

        Aceita ``str``, ``Decimal``, ``int`` ou ``float``. Para ``float``, utiliza
        ``Decimal(str(value))`` para evitar artefatos binários IEEE 754 (ex.: ``0.1``
        resulta em ``1/10``).
        """
        if isinstance(value, bool):
            raise TypeError("Valor decimal não pode ser booleano.")

        if isinstance(value, int):
            return cls(value, 1)

        if isinstance(value, float):
            if not math.isfinite(value):
                raise ValueError(f"Decimal não finito: '{value}'.")
            dec = Decimal(str(value))
        elif isinstance(value, Decimal):
            if not value.is_finite():
                raise ValueError(f"Decimal não finito: '{value}'.")
            dec = value
        elif isinstance(value, str):
            text = value.strip()
            if not text:
                raise ValueError("A representação decimal não pode estar vazia.")
            try:
                dec = Decimal(text)
            except InvalidOperation as exc:
                raise ValueError(f"Decimal inválido: '{value}'.") from exc
            if not dec.is_finite():
                raise ValueError(f"Decimal não finito: '{value}'.")
        else:
            raise TypeError("Valor decimal deve ser str, Decimal, int ou float.")

        sign, digits, exponent = dec.as_tuple()
        if not isinstance(exponent, int):  # pragma: no cover
            raise ValueError(f"Decimal não finito: '{value}'.")

        magnitude = 0
        for digit in digits:
            magnitude = magnitude * 10 + digit

        if sign:
            magnitude = -magnitude

        if exponent >= 0:
            return cls(magnitude * (10**exponent), 1)
        return cls(magnitude, 10 ** (-exponent))

    @classmethod
    def from_repeating_decimal(cls, raw: str) -> Fraction:
        """Constrói a fração geratriz de uma dízima periódica (ex.: '0.(3)', '0.1(6)').

        Também aceita decimais exatos e inteiros (ex.: '0.25', '3') para garantir
        conversão de ida e volta universal com ``to_repeating_decimal()``.
        """
        if not isinstance(raw, str):
            raise TypeError("A dízima periódica deve ser informada como string.")

        text = raw.strip()
        if not text:
            raise ValueError(
                "A representação da dízima periódica não pode estar vazia."
            )

        match = _REPEATING_DECIMAL_RE.match(text)
        if match is None:
            raise ValueError(
                f"Dízima periódica inválida: '{raw}'. "
                "Use o formato 'a.b(c)', 'a.(c)' ou 'a.b'."
            )

        sign_str, int_part, non_rep, rep = match.groups()
        has_dot = "." in text
        if has_dot and not non_rep and not rep:
            raise ValueError(
                f"Dízima periódica inválida: '{raw}'. "
                "Use o formato 'a.b(c)', 'a.(c)' ou 'a.b'."
            )

        sign = -1 if sign_str == "-" else 1
        non_repeating = non_rep or ""

        if rep is None:
            if not non_repeating:
                return cls(sign * int(int_part), 1)
            numerator = int(f"{int_part}{non_repeating}")
            denominator = 10 ** len(non_repeating)
            return cls(sign * numerator, denominator)

        full_number = int(f"{int_part}{non_repeating}{rep}")
        prefix_number = int(f"{int_part}{non_repeating}")
        numerator = full_number - prefix_number
        denominator = (10 ** len(non_repeating)) * (10 ** len(rep) - 1)
        return cls(sign * numerator, denominator)

    @classmethod
    def from_percentage(cls, value: str | Decimal | int | float) -> Fraction:
        """Constrói uma fração a partir de uma porcentagem (ex.: '25%', '33.(3)%')."""
        if isinstance(value, bool):
            raise TypeError("Valor de porcentagem não pode ser booleano.")

        if isinstance(value, str):
            text = value.strip()
            if not text:
                raise ValueError("A representação de porcentagem não pode estar vazia.")
            if text.endswith("%"):
                text = text[:-1].strip()
            if not text or "%" in text:
                raise ValueError(f"Porcentagem inválida: '{value}'.")
            if "(" in text or ")" in text:
                base = cls.from_repeating_decimal(text)
            else:
                base = cls.from_decimal(text)
        elif isinstance(value, (int, float, Decimal)):
            base = cls.from_decimal(value)
        else:
            raise TypeError("Valor de porcentagem deve ser str, Decimal, int ou float.")

        return cls(base.numerator, base.denominator * 100)

    @staticmethod
    def _validate_int(value: object, field_name: str) -> None:
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(f"{field_name} deve ser um número inteiro.")

    @staticmethod
    def _factor_2_and_5(denominator: int) -> tuple[int, int, int]:
        """Decompõe o denominador em (expoente_de_2, expoente_de_5, resto)."""
        twos = 0
        while denominator % 2 == 0:
            denominator //= 2
            twos += 1

        fives = 0
        while denominator % 5 == 0:
            denominator //= 5
            fives += 1

        return twos, fives, denominator

    @property
    def numerator(self) -> int:
        return self._numerator

    @property
    def denominator(self) -> int:
        return self._denominator

    def reciprocal(self) -> Fraction:
        if self._numerator == 0:
            raise ZeroDivisionError("Não existe inverso para uma fração igual a zero.")
        return Fraction(self._denominator, self._numerator)

    def to_float(self) -> float:
        return self._numerator / self._denominator

    def is_terminating_decimal(self) -> bool:
        """Retorna True se a fração irredutível possui representação decimal exata."""
        _, _, remainder = self._factor_2_and_5(self._denominator)
        return remainder == 1

    def to_decimal(self) -> Decimal:
        """Converte a fração para ``Decimal`` exato, independente do contexto.

        Lança ``ValueError`` caso a fração produza dízima periódica.
        """
        twos, fives, remainder = self._factor_2_and_5(self._denominator)
        if remainder != 1:
            raise ValueError(
                f"A fração '{self}' não possui representação decimal exata; "
                "use to_repeating_decimal()."
            )

        if self._numerator == 0:
            return Decimal(0)

        scale = max(twos, fives)
        scaled_num = (
            abs(self._numerator) * (2 ** (scale - twos)) * (5 ** (scale - fives))
        )
        sign = 1 if self._numerator < 0 else 0
        digits = tuple(int(ch) for ch in str(scaled_num))
        return Decimal((sign, digits, -scale))

    def to_repeating_decimal(self) -> str:
        """Converte a fração para string decimal exata ou dízima periódica canônica.

        Exemplos: ``1/4 -> '0.25'``, ``1/3 -> '0.(3)'``, ``1/6 -> '0.1(6)'``.
        """
        sign = "-" if self._numerator < 0 else ""
        integer_part, remainder = divmod(abs(self._numerator), self._denominator)
        if remainder == 0:
            return f"{sign}{integer_part}"

        digits: list[str] = []
        seen_remainders: dict[int, int] = {}

        while remainder != 0 and remainder not in seen_remainders:
            seen_remainders[remainder] = len(digits)
            remainder *= 10
            digit, remainder = divmod(remainder, self._denominator)
            digits.append(str(digit))

        if remainder == 0:
            return f"{sign}{integer_part}.{''.join(digits)}"

        repeat_start = seen_remainders[remainder]
        non_repeating = "".join(digits[:repeat_start])
        repeating = "".join(digits[repeat_start:])
        return f"{sign}{integer_part}.{non_repeating}({repeating})"

    def to_percentage(self, decimal_places: int | None = None) -> str:
        """Converte a fração para porcentagem.

        Quando ``decimal_places`` é ``None``, retorna a representação exata (incluindo
        notação de dízima periódica quando aplicável, ex.: ``1/3 -> '33.(3)%'``),
        garantindo ida e volta exata com ``from_percentage()``.

        Quando ``decimal_places`` é informado, aplica arredondamento *half-up*
        exato para o número de casas decimais especificado.
        """
        scaled = Fraction(self._numerator * 100, self._denominator)
        if decimal_places is None:
            return f"{scaled.to_repeating_decimal()}%"

        self._validate_int(decimal_places, "Casas decimais")
        if decimal_places < 0:
            raise ValueError("Casas decimais não pode ser negativo.")

        factor = 10**decimal_places
        abs_num = abs(scaled.numerator) * factor
        quotient, remainder = divmod(abs_num, scaled.denominator)
        if 2 * remainder >= scaled.denominator:
            quotient += 1

        sign = "-" if scaled.numerator < 0 and quotient != 0 else ""
        if decimal_places == 0:
            return f"{sign}{quotient}%"

        int_part, frac_part = divmod(quotient, factor)
        return f"{sign}{int_part}.{frac_part:0{decimal_places}d}%"

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Fraction):
            return NotImplemented
        return (
            self._numerator == other._numerator
            and self._denominator == other._denominator
        )

    def __hash__(self) -> int:
        return hash((self._numerator, self._denominator))

    def __str__(self) -> str:
        if self._denominator == 1:
            return f"{self._numerator}"
        return f"{self._numerator}/{self._denominator}"

    def __repr__(self) -> str:
        return f"Fraction({self._numerator}, {self._denominator})"
