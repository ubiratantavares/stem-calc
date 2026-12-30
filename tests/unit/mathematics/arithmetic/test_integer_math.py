from stem_calc.mathematics.arithmetic import IntegerMath


def test_integer_math_gcd_and_lcm() -> None:
    assert IntegerMath.gcd(12, 18) == 6
    assert IntegerMath.gcd(-12, 18) == 6
    assert IntegerMath.lcm(3, 7) == 21
    assert IntegerMath.lcm(4, 6) == 12
    assert IntegerMath.lcm(0, 5) == 0
