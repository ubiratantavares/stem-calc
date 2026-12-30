# Arquitetura e Documentação Técnica — `stem-calc`

Esta documentação consolida a visão arquitetural, os módulos Python (`*.py`), as classes implementadas e os fluxos de execução do `stem-calc`, utilizando apenas formatos abertos, gratuitos e versionáveis em texto (sem dependência de imagens externas):

- **Mermaid (Markdown)**: renderizado nativamente no GitHub, GitLab e extensões do VS Code.
- **draw.io (`.drawio`)**: diagramas visuais de alta fidelidade em XML aberto, editáveis gratuitamente em [app.diagrams.net](https://app.diagrams.net/), no aplicativo desktop draw.io ou via extensão **Draw.io Integration** (`hediet.vscode-drawio`) no VS Code.

> **Diagramas draw.io disponíveis:**
>
> - [Arquitetura Hexagonal Híbrida](../diagramas/arquitetura-hexagonal.drawio)
> - [Diagrama de Classes e Fluxo do Módulo de Frações](../diagramas/classes-e-fluxo-fracoes.drawio)

______________________________________________________________________

## 1. Arquitetura Hexagonal Híbrida e Fronteiras

A organização segue a [ADR-0001](../adr/0001-arquitetura-hexagonal-hibrida.md): portas e adaptadores compartilhados ficam na raiz do pacote (`core/` e `adapters/`), enquanto cada disciplina mantém seus tópicos enxutos com `domain/` e `application/`.

```mermaid
flowchart TB
    subgraph External["Atores Externos"]
        CLIUser["Usuário de Terminal (stem-calc / python -m stem_calc)"]
        PyUser["Código Consumidor (Biblioteca Python)"]
    end

    subgraph Inbound["Driving Adapters (adapters/inbound)"]
        MainMod["__main__.py"]
        CLI["cli.py — Composition Root (build_parser / main)"]
    end

    subgraph Core["Núcleo Compartilhado (core)"]
        Result["results.py (CalculationResult)"]
        Port["ports/presenter.py (ResultPresenter Protocol)"]
    end

    subgraph Outbound["Driven Adapters (adapters/outbound)"]
        Console["console_presenter.py (ConsolePresenter)"]
    end

    subgraph Math["Disciplina: mathematics"]
        IntMath["arithmetic/integer_math.py — IntegerMath (gcd, lcm)"]
        subgraph Fractions["Tópico: arithmetic/fractions"]
            Facade["__init__.py (Fachada Pública)"]
            App["application/use_cases.py (ExecuteFractionCalculation)"]
            subgraph Domain["domain/"]
                Frac["fraction.py (Fraction)"]
                Ops["operations.py (FractionOperation + 4 operações)"]
            end
        end
    end

    subgraph Future["Disciplinas Planejadas"]
        Phys["physics/"]
        Chem["chemistry/"]
        CS["computer_science/"]
    end

    CLIUser --> MainMod
    CLIUser --> CLI
    MainMod --> CLI
    PyUser --> Facade

    CLI --> Facade
    CLI --> Console
    Facade --> App
    Facade --> Frac
    Facade --> Ops

    App --> Frac
    App --> Ops
    App --> Result
    App --> Port

    Ops --> Frac
    Ops --> IntMath
    Frac --> IntMath

    Console -. "implementa Protocol" .-> Port
    Console --> Result
```

### Regras de Dependência Garantidas por Teste

As fronteiras arquiteturais são verificadas via análise AST em `tests/architecture/test_hexagonal_boundaries.py`:

| Camada / Escopo | Pode importar | Proibido importar |
| --- | --- | --- |
| `core/` | Apenas stdlib e `core/` | `adapters/`, `mathematics/`, `physics/`, `chemistry/`, `computer_science/` |
| `**/domain/` | Stdlib, `domain/` e utilitários puros da área (ex.: `IntegerMath`) | `application/`, `adapters/` |
| `**/application/` | `domain/` e `core/` | `adapters/` |
| Disciplinas | Estruturas próprias + `core/` | Diretórios locais `adapters/` ou `ports/` duplicados |
| `adapters/inbound/` | Tudo (atua como *Composition Root*) | — |

______________________________________________________________________

## 2. Diagrama de Classes Completo

Representação fiel de todas as classes, protocolos, atributos e métodos implementados em `src/stem_calc/`.

```mermaid
classDiagram
    direction TB

    class CalculationResult~T~ {
        <<dataclass frozen slots>>
        +str operation
        +tuple operands
        +T value
        +str | None expression
    }

    class ResultPresenter {
        <<Protocol>>
        +present(calculation: CalculationResult) str
    }

    class ConsolePresenter {
        +present(calculation: CalculationResult) str
    }

    class ExecuteFractionCalculation {
        -ResultPresenter | None _presenter
        +__init__(presenter: ResultPresenter | None = None)
        +execute(operation: FractionOperation, fractions: tuple, operation_name: str | None = None) CalculationResult
    }

    class Fraction {
        <<Value Object imutável>>
        -int _numerator
        -int _denominator
        +__init__(numerator: int, denominator: int = 1)
        +from_str(raw: str)$ Fraction
        +from_decimal(value: str | Decimal | int | float)$ Fraction
        +from_repeating_decimal(raw: str)$ Fraction
        +from_percentage(value: str | Decimal | int | float)$ Fraction
        +numerator() int
        +denominator() int
        +reciprocal() Fraction
        +to_float() float
        +is_terminating_decimal() bool
        +to_decimal() Decimal
        +to_repeating_decimal() str
        +to_percentage(decimal_places: int | None = None) str
        +__eq__(other: object) bool
        +__hash__() int
        +__str__() str
        +__repr__() str
    }

    class IntegerMath {
        <<Utility>>
        +gcd(a: int, b: int)$ int
        +lcm(a: int, b: int)$ int
    }

    class FractionOperation {
        <<abstract ABC>>
        +str name
        +str symbol
        +apply(left: Fraction, right: Fraction)* Fraction
    }

    class _CommonDenominatorOperation {
        <<abstract>>
        #_align_numerators(left: Fraction, right: Fraction)$ tuple
    }

    class AddOperation {
        +str name = "soma"
        +str symbol = "+"
        +apply(left: Fraction, right: Fraction) Fraction
    }

    class SubtractOperation {
        +str name = "subtração"
        +str symbol = "-"
        +apply(left: Fraction, right: Fraction) Fraction
    }

    class MultiplyOperation {
        +str name = "multiplicação"
        +str symbol = "*"
        +apply(left: Fraction, right: Fraction) Fraction
    }

    class DivideOperation {
        +str name = "divisão"
        +str symbol = "/"
        +apply(left: Fraction, right: Fraction) Fraction
    }

    ConsolePresenter ..|> ResultPresenter : implementa estruturalmente
    ConsolePresenter ..> CalculationResult : formata e imprime
    ResultPresenter ..> CalculationResult : recebe

    ExecuteFractionCalculation o--> "0..1" ResultPresenter : _presenter
    ExecuteFractionCalculation ..> FractionOperation : executa
    ExecuteFractionCalculation ..> Fraction : valida e reduz
    ExecuteFractionCalculation ..> CalculationResult : cria e retorna

    FractionOperation <|-- _CommonDenominatorOperation
    _CommonDenominatorOperation <|-- AddOperation
    _CommonDenominatorOperation <|-- SubtractOperation
    FractionOperation <|-- MultiplyOperation
    FractionOperation <|-- DivideOperation

    FractionOperation ..> Fraction : opera sobre
    _CommonDenominatorOperation ..> IntegerMath : usa lcm()
    Fraction ..> IntegerMath : usa gcd() na normalização
```

______________________________________________________________________

## 3. Fluxo de Execução Ponta a Ponta (CLI)

Sequência completa de chamadas ao executar `uv run stem-calc math fractions add 1/3 2/7` (incluindo o tratamento de erros):

```mermaid
sequenceDiagram
    autonumber
    actor User as Usuário (Terminal)
    participant Entry as __main__.py / script stem-calc
    participant CLI as cli.py (main / _handle_fractions)
    participant Frac as Fraction (domain)
    participant UC as ExecuteFractionCalculation
    participant Op as AddOperation (domain)
    participant Math as IntegerMath
    participant Out as ConsolePresenter (outbound)

    User->>Entry: uv run stem-calc math fractions add 1/3 2/7
    Entry->>CLI: main(argv)
    CLI->>CLI: build_parser().parse_args(argv)

    alt Erro de sintaxe (argparse)
        CLI-->>User: stderr: usage + erro (exit code 2)
    else Argumentos válidos
        CLI->>CLI: _handle_fractions(args)
        CLI->>Op: _FRACTION_OPERATIONS["add"]()
        loop Para cada operando em args.operands
            CLI->>Frac: Fraction.from_str(raw)
            Frac->>Math: IntegerMath.gcd(num, den)
            Math-->>Frac: divisor
            Frac-->>CLI: Fraction normalizada
        end

        CLI->>Out: ConsolePresenter()
        CLI->>UC: ExecuteFractionCalculation(presenter)
        CLI->>UC: execute(operation, fractions)

        alt Menos de 2 frações ou erro de domínio (ex.: divisão por 0)
            UC-->>CLI: raise ValueError / ZeroDivisionError
            CLI-->>User: stderr: "Erro: <detalhe>" (exit code 1)
        else Cálculo válido
            loop Redução da esquerda para a direita
                UC->>Op: apply(acumulado, proxima)
                Op->>Math: IntegerMath.lcm(d1, d2)
                Math-->>Op: common_den
                Op->>Frac: Fraction(novo_num, common_den)
                Frac->>Math: IntegerMath.gcd(novo_num, common_den)
                Math-->>Frac: divisor
                Frac-->>Op: Fraction simplificada
                Op-->>UC: resultado parcial
            end
            UC->>Out: present(CalculationResult)
            Out-->>User: stdout: "1/3 + 2/7 = 13/21"
            Out-->>UC: "1/3 + 2/7 = 13/21"
            UC-->>CLI: CalculationResult
            CLI-->>Entry: return 0
            Entry-->>User: exit code 0
        end
    end
```

______________________________________________________________________

## 4. Mapa de Pacotes, Scripts (`*.py`) e Pirâmide de Testes

```mermaid
flowchart LR
    subgraph Src["src/stem_calc/"]
        S1["__init__.py (CalculationResult, ResultPresenter, __version__)"]
        S2["__main__.py (Entrypoint python -m stem_calc)"]
        subgraph SCore["core/"]
            SC1["results.py (CalculationResult)"]
            SC2["ports/presenter.py (ResultPresenter)"]
        end
        subgraph SAdapters["adapters/"]
            SA1["inbound/cli.py (build_parser, main)"]
            SA2["outbound/console_presenter.py (ConsolePresenter)"]
        end
        subgraph SMath["mathematics/arithmetic/"]
            SM1["integer_math.py (IntegerMath)"]
            SM2["fractions/__init__.py (Fachada)"]
            SM3["fractions/domain/fraction.py (Fraction)"]
            SM4["fractions/domain/operations.py (Operations)"]
            SM5["fractions/application/use_cases.py (UseCase)"]
        end
    end

    subgraph Tests["tests/"]
        subgraph TUnit["unit/"]
            TU1["core/test_results.py"]
            TU2["mathematics/arithmetic/test_integer_math.py"]
            TU3["fractions/test_fraction.py"]
            TU4["fractions/test_operations.py"]
            TU5["fractions/test_use_cases.py"]
        end
        subgraph TInt["integration/adapters/"]
            TI1["test_cli.py"]
            TI2["test_console_presenter.py"]
        end
        subgraph TArch["architecture/"]
            TA1["test_hexagonal_boundaries.py"]
        end
    end

    TU1 -.-> SC1
    TU2 -.-> SM1
    TU3 -.-> SM3
    TU4 -.-> SM4
    TU5 -.-> SM5
    TI1 -.-> SA1
    TI2 -.-> SA2
    TA1 -. "valida imports AST" .-> Src
```

______________________________________________________________________

## 5. Inventário de Scripts Python (`src/stem_calc/`)

| Arquivo | Camada | Símbolos Principais | Responsabilidade |
| --- | --- | --- | --- |
| `src/stem_calc/__init__.py` | Raiz | `CalculationResult`, `ResultPresenter`, `__version__` | Exportação de contratos globais e versão do pacote. |
| `src/stem_calc/__main__.py` | Entrypoint | `main()` | Permite execução via `python -m stem_calc` propagando o exit code. |
| `src/stem_calc/core/results.py` | Core | `CalculationResult[T]` | Dataclass imutável (`frozen`, `slots`) que padroniza o retorno de qualquer cálculo STEM. |
| `src/stem_calc/core/ports/presenter.py` | Core (Driven Port) | `ResultPresenter` | `Protocol` para desacoplar casos de uso da forma de apresentação de saída. |
| `src/stem_calc/adapters/inbound/cli.py` | Inbound Adapter | `build_parser`, `main`, `_handle_fractions` | *Composition Root* do CLI: define subcomandos `argparse`, instancia domínio/caso de uso/presenter e traduz exceções em `stderr` + exit code `1`. |
| `src/stem_calc/adapters/outbound/console_presenter.py` | Outbound Adapter | `ConsolePresenter` | Implementa `ResultPresenter` imprimindo `<expressão> = <valor>` (ou `<op>(<operandos>) = <valor>`) no `stdout`. |
| `src/stem_calc/mathematics/arithmetic/integer_math.py` | Utilitário de Área | `IntegerMath` (`gcd`, `lcm`) | Operações puras de aritmética inteira (MDC por Euclides e MMC otimizado para coprimos). |
| `src/stem_calc/mathematics/arithmetic/fractions/__init__.py` | Fachada do Tópico | Reexporta domínio + caso de uso | Ponto único e ergonômico de import para consumidores da biblioteca Python e da CLI. |
| `src/stem_calc/mathematics/arithmetic/fractions/domain/fraction.py` | Domínio | `Fraction` | Value Object imutável (`__slots__`) com normalização via MDC, `from_str()`, `reciprocal()`, `to_float()` e conversões exatas de ida e volta para decimal (`from_decimal`/`to_decimal`/`is_terminating_decimal`), dízima periódica (`from_repeating_decimal`/`to_repeating_decimal`) e porcentagem (`from_percentage`/`to_percentage`). |
| `src/stem_calc/mathematics/arithmetic/fractions/domain/operations.py` | Domínio | `FractionOperation`, `_CommonDenominatorOperation`, `AddOperation`, `SubtractOperation`, `MultiplyOperation`, `DivideOperation` | Hierarquia polimórfica (Strategy/Template Method) de operações binárias puras entre frações. |
| `src/stem_calc/mathematics/arithmetic/fractions/application/use_cases.py` | Aplicação | `ExecuteFractionCalculation` | Orquestra a redução de 2 ou mais frações com uma `FractionOperation`, constrói `CalculationResult[Fraction]` e aciona `ResultPresenter` opcionalmente. |
| `src/stem_calc/{physics,chemistry,computer_science}/__init__.py` | Disciplinas | — | Pacotes reservados para expansão modular conforme [ADR-0001](../adr/0001-arquitetura-hexagonal-hibrida.md). |

______________________________________________________________________

## 6. Como Visualizar e Editar os Diagramas Gratuitamente

1. **Mermaid (neste arquivo)**:
   - Visualização automática no GitHub/GitLab.
   - Localmente no VS Code: extensão gratuita **Markdown Preview Mermaid Support** (`bierner.markdown-mermaid`).
1. **draw.io (`docs/diagramas/*.drawio`)**:
   - Web (gratuito, sem cadastro): abra em [app.diagrams.net](https://app.diagrams.net/) (*File -> Open from -> Device*).
   - VS Code (offline e integrado ao Git): extensão gratuita **Draw.io Integration** (`hediet.vscode-drawio`), permitindo editar o `.drawio` diretamente no editor.
   - Exportação sob demanda para SVG/PNG/PDF direto do draw.io quando precisar incluir em apresentações ou relatórios, sem precisar versionar imagens binárias no repositório.
