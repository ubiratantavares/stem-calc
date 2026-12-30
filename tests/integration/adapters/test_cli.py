import pytest

from stem_calc.adapters.inbound import main


@pytest.mark.parametrize(
    ("argv", "expected_output"),
    [
        (["math", "fractions", "add", "1/3", "2/7"], "1/3 + 2/7 = 13/21\n"),
        (["math", "fractions", "sub", "1/3", "2/7"], "1/3 - 2/7 = 1/21\n"),
        (["math", "fractions", "mul", "1/3", "2/7"], "1/3 * 2/7 = 2/21\n"),
        (["math", "fractions", "div", "1/3", "2/7"], "1/3 / 2/7 = 7/6\n"),
        (["math", "fractions", "add", "1/2", "1/3", "1/6"], "1/2 + 1/3 + 1/6 = 1\n"),
        (["math", "fractions", "add", "--", "-1/2", "3/4"], "-1/2 + 3/4 = 1/4\n"),
        (
            ["math", "fractions", "add", "0.5", "25%", "0.(3)"],
            "1/2 + 1/4 + 1/3 = 13/12\n",
        ),
        (
            ["math", "fractions", "mul", "33.(3)%", "0.1(6)"],
            "1/3 * 1/6 = 1/18\n",
        ),
    ],
)
def test_cli_fractions_success(
    argv: list[str],
    expected_output: str,
    capsys: pytest.CaptureFixture[str],
) -> None:
    exit_code = main(argv)
    captured = capsys.readouterr()

    assert exit_code == 0
    assert captured.out == expected_output
    assert captured.err == ""


@pytest.mark.parametrize(
    "argv",
    [
        ["math", "fractions", "add", "1/3"],
        ["math", "fractions", "add", "1/3", "invalid"],
        ["math", "fractions", "div", "1/3", "0"],
    ],
)
def test_cli_fractions_errors(
    argv: list[str],
    capsys: pytest.CaptureFixture[str],
) -> None:
    exit_code = main(argv)
    captured = capsys.readouterr()

    assert exit_code == 1
    assert captured.out == ""
    assert captured.err.startswith("Erro: ")
