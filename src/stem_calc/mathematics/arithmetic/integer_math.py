class IntegerMath:
    """Utilitários puros de aritmética inteira."""

    @staticmethod
    def gcd(a: int, b: int) -> int:
        """Calcula o MDC pelo algoritmo de Euclides."""
        a, b = abs(a), abs(b)
        while b != 0:
            a, b = b, a % b
        return a

    @staticmethod
    def lcm(a: int, b: int) -> int:
        """Calcula o MMC, usando produto direto quando os números são coprimos."""
        a, b = abs(a), abs(b)
        if a == 0 or b == 0:
            return 0
        divisor = IntegerMath.gcd(a, b)
        if divisor == 1:
            return a * b
        return (a // divisor) * b
