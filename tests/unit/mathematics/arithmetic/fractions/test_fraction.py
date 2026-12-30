from decimal import Decimal

import pytest

from stem_calc.mathematics.arithmetic.fractions import Fraction


def test_fraction_invariants_and_normalization() -> None:
    f = Fraction(2, -4)

    assert f.numerator == -1
    assert f.denominator == 2
    assert str(f) == "-1/2"
    assert repr(f) == "Fraction(-1, 2)"
    assert f.to_float() == -0.5
    assert hash(f) == hash(Fraction(-1, 2))
    assert (f == "-1/2") is False
    assert str(Fraction(4, 2)) == "2"
    assert Fraction(0, -5) == Fraction(0, 1)

    with pytest.raises(ValueError):
        Fraction(1, 0)
    with pytest.raises(TypeError):
        Fraction(True, 2)
    with pytest.raises(ZeroDivisionError):
        Fraction(0, 3).reciprocal()


def test_fraction_is_strictly_immutable() -> None:
    f = Fraction(1, 2)

    with pytest.raises(AttributeError):
        f._numerator = 9
    with pytest.raises(AttributeError):
        del f._numerator


def test_fraction_from_str() -> None:
    assert Fraction.from_str("1/3") == Fraction(1, 3)
    assert Fraction.from_str(" -4 / 6 ") == Fraction(-2, 3)
    assert Fraction.from_str("5") == Fraction(5, 1)
    assert Fraction.from_str("0.75") == Fraction(3, 4)
    assert Fraction.from_str("-1.25") == Fraction(-5, 4)
    assert Fraction.from_str("0.(3)") == Fraction(1, 3)
    assert Fraction.from_str("0.1(6)") == Fraction(1, 6)
    assert Fraction.from_str("25%") == Fraction(1, 4)
    assert Fraction.from_str("33.(3)%") == Fraction(1, 3)

    for invalid in ("", "   ", "abc", "1/a", "1/0", "1/2/3", "1.5/2", "25%/2"):
        with pytest.raises(ValueError):
            Fraction.from_str(invalid)


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("0", Fraction(0, 1)),
        ("0.0", Fraction(0, 1)),
        ("-0.00", Fraction(0, 1)),
        ("5", Fraction(5, 1)),
        ("-3", Fraction(-3, 1)),
        ("0.75", Fraction(3, 4)),
        (" +00.500 ", Fraction(1, 2)),
        (".5", Fraction(1, 2)),
        ("5.", Fraction(5, 1)),
        ("-0.125", Fraction(-1, 8)),
        ("1.5e-2", Fraction(3, 200)),
        ("2.5E+2", Fraction(250, 1)),
        (0, Fraction(0, 1)),
        (-7, Fraction(-7, 1)),
        (0.1, Fraction(1, 10)),
        (0.3, Fraction(3, 10)),
        (-1.75, Fraction(-7, 4)),
        (1e-5, Fraction(1, 100_000)),
        (Decimal("0.005"), Fraction(1, 200)),
        (Decimal("-0.00"), Fraction(0, 1)),
        (Decimal("1E-10"), Fraction(1, 10_000_000_000)),
    ],
)
def test_fraction_from_decimal(
    raw: str | Decimal | int | float, expected: Fraction
) -> None:
    assert Fraction.from_decimal(raw) == expected


def test_fraction_from_decimal_errors() -> None:
    for bad_type in (True, False, None, [1], object()):
        with pytest.raises(TypeError):
            Fraction.from_decimal(bad_type)  # type: ignore[arg-type]

    for bad_value in (
        "",
        "   ",
        "abc",
        "0.(3)",
        "1/2",
        "25%",
        "0,5",
        "NaN",
        "Infinity",
        float("nan"),
        float("inf"),
        float("-inf"),
        Decimal("NaN"),
        Decimal("sNaN"),
        Decimal("Infinity"),
        Decimal("-Infinity"),
    ):
        with pytest.raises(ValueError):
            Fraction.from_decimal(bad_value)


def test_fraction_to_decimal_and_terminating_check() -> None:
    exact_cases = [
        (Fraction(0, 1), Decimal("0")),
        (Fraction(4, 2), Decimal("2")),
        (Fraction(-4, 2), Decimal("-2")),
        (Fraction(3, 6), Decimal("0.5")),
        (Fraction(3, 4), Decimal("0.75")),
        (Fraction(-1, 8), Decimal("-0.125")),
        (Fraction(1, 200), Decimal("0.005")),
        (Fraction(7, 125), Decimal("0.056")),
        (Fraction(1, 40), Decimal("0.025")),
    ]
    for fraction, expected_decimal in exact_cases:
        assert fraction.is_terminating_decimal() is True
        dec = fraction.to_decimal()
        assert dec == expected_decimal
        assert Fraction.from_decimal(dec) == fraction

    # Precisão além dos 28 dígitos padrão do contexto Decimal (2**40)
    tiny = Fraction(1, 2**40)
    assert tiny.is_terminating_decimal() is True
    assert Fraction.from_decimal(tiny.to_decimal()) == tiny

    for non_terminating in (
        Fraction(1, 3),
        Fraction(1, 6),
        Fraction(1, 7),
        Fraction(1, 9),
        Fraction(7, 12),
        Fraction(-5, 14),
    ):
        assert non_terminating.is_terminating_decimal() is False
        with pytest.raises(ValueError, match="to_repeating_decimal"):
            non_terminating.to_decimal()


@pytest.mark.parametrize(
    ("raw", "expected_fraction", "expected_canonical"),
    [
        ("0.(3)", Fraction(1, 3), "0.(3)"),
        ("-0.(3)", Fraction(-1, 3), "-0.(3)"),
        (" +0.(142857) ", Fraction(1, 7), "0.(142857)"),
        ("0.(09)", Fraction(1, 11), "0.(09)"),
        ("0.1(6)", Fraction(1, 6), "0.1(6)"),
        ("-2.3(18)", Fraction(-51, 22), "-2.3(18)"),
        ("0.00(3)", Fraction(1, 300), "0.00(3)"),
        ("0.0(09)", Fraction(1, 110), "0.0(09)"),
        ("0.58(3)", Fraction(7, 12), "0.58(3)"),
        ("2.(3)", Fraction(7, 3), "2.(3)"),
        # Casos de borda degenerados / redundantes
        ("0.(9)", Fraction(1, 1), "1"),
        ("1.(9)", Fraction(2, 1), "2"),
        ("-0.(9)", Fraction(-1, 1), "-1"),
        ("0.2(9)", Fraction(3, 10), "0.3"),
        ("0.(0)", Fraction(0, 1), "0"),
        ("-0.(0)", Fraction(0, 1), "0"),
        ("3.(0)", Fraction(3, 1), "3"),
        ("0.(33)", Fraction(1, 3), "0.(3)"),
        ("0.3(3)", Fraction(1, 3), "0.(3)"),
        # Decimais exatos e inteiros aceitos na ida e volta
        ("0", Fraction(0, 1), "0"),
        ("-2", Fraction(-2, 1), "-2"),
        ("0.25", Fraction(1, 4), "0.25"),
        ("-0.375", Fraction(-3, 8), "-0.375"),
    ],
)
def test_fraction_repeating_decimal_round_trip(
    raw: str, expected_fraction: Fraction, expected_canonical: str
) -> None:
    parsed = Fraction.from_repeating_decimal(raw)
    assert parsed == expected_fraction
    assert parsed.to_repeating_decimal() == expected_canonical
    assert Fraction.from_repeating_decimal(expected_canonical) == expected_fraction


def test_fraction_repeating_decimal_long_periods_and_grid_round_trip() -> None:
    assert Fraction(1, 17).to_repeating_decimal() == "0.(0588235294117647)"
    assert Fraction.from_repeating_decimal("0.(0588235294117647)") == Fraction(1, 17)

    for num in range(-15, 16):
        for den in range(1, 31):
            frac = Fraction(num, den)
            rep = frac.to_repeating_decimal()
            assert Fraction.from_repeating_decimal(rep) == frac


def test_fraction_from_repeating_decimal_errors() -> None:
    for bad_type in (123, 0.3, None, Decimal("0.3")):
        with pytest.raises(TypeError):
            Fraction.from_repeating_decimal(bad_type)  # type: ignore[arg-type]

    for invalid in (
        "",
        "   ",
        "abc",
        "0.()",
        "1(3)",
        "0.(3)4",
        "0.((3))",
        "0.(3)(4)",
        "0.(-3)",
        "0.333...",
        "5.",
        ".(3)",
        "0.(3",
        "0.3)",
        "--0.(3)",
        "1/3",
    ):
        with pytest.raises(ValueError):
            Fraction.from_repeating_decimal(invalid)


@pytest.mark.parametrize(
    ("raw", "expected_fraction", "expected_percentage"),
    [
        ("0%", Fraction(0, 1), "0%"),
        ("25%", Fraction(1, 4), "25%"),
        ("25", Fraction(1, 4), "25%"),
        (" 12.5 % ", Fraction(1, 8), "12.5%"),
        ("-150%", Fraction(-3, 2), "-150%"),
        ("+0.25%", Fraction(1, 400), "0.25%"),
        ("33.(3)%", Fraction(1, 3), "33.(3)%"),
        ("16.(6)%", Fraction(1, 6), "16.(6)%"),
        ("14.(285714)%", Fraction(1, 7), "14.(285714)%"),
        ("-66.(6)%", Fraction(-2, 3), "-66.(6)%"),
        ("99.(9)%", Fraction(1, 1), "100%"),
        (25, Fraction(1, 4), "25%"),
        (12.5, Fraction(1, 8), "12.5%"),
        (Decimal("0.5"), Fraction(1, 200), "0.5%"),
        (0, Fraction(0, 1), "0%"),
    ],
)
def test_fraction_percentage_exact_round_trip(
    raw: str | Decimal | int | float,
    expected_fraction: Fraction,
    expected_percentage: str,
) -> None:
    parsed = Fraction.from_percentage(raw)
    assert parsed == expected_fraction
    assert parsed.to_percentage() == expected_percentage
    assert Fraction.from_percentage(expected_percentage) == expected_fraction


def test_fraction_percentage_grid_round_trip() -> None:
    for num in range(-12, 13):
        for den in range(1, 25):
            frac = Fraction(num, den)
            pct = frac.to_percentage()
            assert pct.endswith("%")
            assert Fraction.from_percentage(pct) == frac


def test_fraction_to_percentage_with_decimal_places() -> None:
    assert Fraction(1, 3).to_percentage(decimal_places=2) == "33.33%"
    assert Fraction(2, 3).to_percentage(decimal_places=2) == "66.67%"
    assert Fraction(1, 4).to_percentage(decimal_places=2) == "25.00%"
    assert Fraction(1, 8).to_percentage(decimal_places=0) == "13%"
    assert Fraction(-1, 8).to_percentage(decimal_places=0) == "-13%"
    assert Fraction(-1, 10_000).to_percentage(decimal_places=1) == "0.0%"
    assert Fraction(0, 1).to_percentage(decimal_places=2) == "0.00%"
    assert Fraction(1, 2000).to_percentage(decimal_places=2) == "0.05%"
    assert Fraction(1, 3).to_percentage(decimal_places=35) == f"33.{'3' * 35}%"

    with pytest.raises(ValueError):
        Fraction(1, 2).to_percentage(decimal_places=-1)
    for bad_places in (True, 1.5, "2"):
        with pytest.raises(TypeError):
            Fraction(1, 2).to_percentage(decimal_places=bad_places)  # type: ignore[arg-type]


def test_fraction_from_percentage_errors() -> None:
    for bad_type in (True, False, None, [25]):
        with pytest.raises(TypeError):
            Fraction.from_percentage(bad_type)  # type: ignore[arg-type]

    for bad_value in (
        "",
        "   ",
        "%",
        "%%",
        "25%%",
        "%25",
        "abc%",
        "1/2%",
        float("nan"),
        float("inf"),
        Decimal("Infinity"),
    ):
        with pytest.raises(ValueError):
            Fraction.from_percentage(bad_value)
