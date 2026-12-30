# stem-calc

Repositório modular em arquitetura hexagonal híbrida para cálculos de Matemática, Física, Química e Ciência da Computação, utilizável como **biblioteca Python** e **CLI**.

## Estrutura do Projeto

```text
src/stem_calc/
├── core/               # Contratos e tipos compartilhados (CalculationResult, ResultPresenter)
├── adapters/
│   ├── inbound/        # Entrypoint CLI (stem-calc / python -m stem_calc)
│   └── outbound/       # Adaptadores de saída (ConsolePresenter)
├── mathematics/        # Matemática (ex.: arithmetic/fractions)
├── physics/            # Física
├── chemistry/          # Química
└── computer_science/   # Ciência da Computação
```

Consulte [ADR-0001](docs/adr/0001-arquitetura-hexagonal-hibrida.md) para as regras arquiteturais e o guia de criação de novos módulos, e a [Documentação Arquitetural e Diagramas](docs/arquitetura/visao-geral.md) para os diagramas Mermaid e arquivos `.drawio` ([arquitetura hexagonal](docs/diagramas/arquitetura-hexagonal.drawio) e [classes do módulo de frações](docs/diagramas/classes-e-fluxo-fracoes.drawio)).

## Uso

### CLI

```bash
uv run stem-calc math fractions add 1/3 2/7
uv run stem-calc math fractions sub 1/3 2/7
uv run stem-calc math fractions mul 1/3 2/7
uv run stem-calc math fractions div 1/3 2/7
uv run python -m stem_calc math fractions add -- -1/2 3/4
uv run stem-calc math fractions add 0.5 25% "0.(3)"
```

### Biblioteca Python

```python
from stem_calc.mathematics.arithmetic.fractions import (
    AddOperation,
    ExecuteFractionCalculation,
    Fraction,
)

use_case = ExecuteFractionCalculation()
result = use_case.execute(AddOperation(), (Fraction(1, 3), Fraction(2, 7)))
print(f"{result.expression} = {result.value}")  # 1/3 + 2/7 = 13/21

# Conversões de ida e volta (decimal exato, dízima periódica e porcentagem)
f_dec = Fraction.from_decimal(
    "0.75"
)  # Fraction(3, 4) -> f_dec.to_decimal() == Decimal("0.75")
f_rep = Fraction.from_repeating_decimal(
    "0.1(6)"
)  # Fraction(1, 6) -> f_rep.to_repeating_decimal() == "0.1(6)"
f_pct = Fraction.from_percentage(
    "33.(3)%"
)  # Fraction(1, 3) -> f_pct.to_percentage(decimal_places=2) == "33.33%"
```

## Teste Manual via CLI

O teste manual via CLI exercita a aplicação de ponta a ponta — da linha de comando até o domínio e de volta ao terminal — passando por toda a arquitetura hexagonal do projeto.

### 1. Como o comando entra na aplicação

Existem duas formas equivalentes de disparar o CLI:

1. **Via script instalado (`uv run stem-calc ...`)**: em `pyproject.toml`, o script `stem-calc` aponta para `stem_calc.adapters.inbound.cli:main`, e o `uv run` executa o comando dentro da `.venv` do projeto.
1. **Via módulo Python (`uv run python -m stem_calc ...`)**: executa `src/stem_calc/__main__.py`, que invoca `main()` e encerra o processo com `raise SystemExit(main())`.

### 2. Estrutura do comando

A gramática do CLI é definida com `argparse` em `src/stem_calc/adapters/inbound/cli.py`:

```text
stem-calc <DISCIPLINA> <TOPICO> <OPERACAO> <FRACAO> <FRACAO> [...]
```

- **`DISCIPLINA`**: atualmente `math`.
- **`TOPICO`**: atualmente `fractions`.
- **`OPERACAO`**: `add`, `sub`, `mul` ou `div`.
- **`FRACAO`**: 2 ou mais valores nos formatos `a/b`, inteiro `a`, decimal exato (`0.75`), dízima periódica (`"0.(3)"`) ou porcentagem (`25%`, `"33.(3)%"`). Com 3+ operandos, a operação é aplicada da esquerda para a direita.

Você pode consultar a ajuda interativa em qualquer nível:

```bash
uv run stem-calc --help
uv run stem-calc math --help
uv run stem-calc math fractions --help
```

> **Uso de `--` com frações negativas:** o `argparse` interpreta argumentos que começam com `-` (como `-1/2`) como opções/flags. Use `--` antes dos operandos (`add -- -1/2 3/4`) para indicar que os valores seguintes são argumentos posicionais.

### 3. Fluxo interno durante uma execução manual

Ao executar `uv run stem-calc math fractions add 1/3 2/7`:

1. **Adapter de entrada (`src/stem_calc/adapters/inbound/cli.py`)**: `main()` faz o parse dos argumentos, chama `_handle_fractions(args)` e seleciona a operação em `_FRACTION_OPERATIONS` (`add` -> `AddOperation`).
1. **Conversão e validação de domínio (`src/stem_calc/mathematics/arithmetic/fractions/domain/fraction.py`)**: cada string é convertida via `Fraction.from_str()` (suportando `a/b`, inteiro, decimal exato, dízima periódica e porcentagem), que valida o formato, rejeita denominador `0` e simplifica a fração (ex.: `2/4` -> `1/2`, `6/3` -> `2`).
1. **Caso de uso (`src/stem_calc/mathematics/arithmetic/fractions/application/use_cases.py`)**: `ExecuteFractionCalculation` recebe um `ConsolePresenter`, valida que há pelo menos 2 frações, calcula o resultado e monta um `CalculationResult`.
1. **Adapter de saída (`src/stem_calc/adapters/outbound/console_presenter.py`)**: `ConsolePresenter.present()` formata e imprime no `stdout` (`1/3 + 2/7 = 13/21`).

### 4. O que validar nos testes manuais (cenários e códigos de saída)

Além da saída impressa, valide o **código de saída** do processo (`echo $?` no bash):

- **Sucesso (`stdout` + exit code `0`):**

  ```bash
  # Operação básica -> 1/3 + 2/7 = 13/21 (exit=0)
  uv run stem-calc math fractions add 1/3 2/7; echo "exit=$?"

  # Múltiplos operandos + simplificação para inteiro -> 1/2 + 1/3 + 1/6 = 1 (exit=0)
  uv run stem-calc math fractions add 1/2 1/3 1/6; echo "exit=$?"

  # Fração negativa (usando --) -> -1/2 + 3/4 = 1/4 (exit=0)
  uv run stem-calc math fractions add -- -1/2 3/4; echo "exit=$?"

  # Mistura de decimal, porcentagem e dízima -> 1/2 + 1/4 + 1/3 = 13/12 (exit=0)
  uv run stem-calc math fractions add 0.5 25% "0.(3)"; echo "exit=$?"
  ```

- **Erro de domínio/entrada (`stderr` iniciando com `Erro: ` + exit code `1`):**

  ```bash
  # Menos de 2 frações
  uv run stem-calc math fractions add 1/3; echo "exit=$?"

  # Formato inválido
  uv run stem-calc math fractions add 1/3 invalido; echo "exit=$?"

  # Divisão por zero
  uv run stem-calc math fractions div 1/3 0; echo "exit=$?"
  ```

- **Erro de sintaxe do CLI (`stderr` do `argparse` + exit code `2`):**

  ```bash
  # Operação inexistente
  uv run stem-calc math fractions pow 1/2 2; echo "exit=$?"
  ```

Esse mesmo contrato (`stdout`, `stderr` e código de saída) é verificado automaticamente em `tests/integration/adapters/test_cli.py`.

## Desenvolvimento e Qualidade

```bash
uv run pytest --cov=stem_calc --cov-report=term-missing
uv run ruff check .
uv run ruff format --check .
uv run mypy src tests
uv run mdformat --check README.md docs/
```
