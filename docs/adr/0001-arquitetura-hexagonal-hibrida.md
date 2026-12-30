# ADR-0001: Arquitetura Hexagonal Híbrida para Módulos STEM

- **Status:** Aceito
- **Data:** 2026-12-30

## Contexto

O repositório `stem-calc` abrange múltiplas disciplinas (`mathematics`, `physics`, `chemistry`, `computer_science`) e diversos subtópicos dentro de cada uma.

No desenho inicial, o tópico `fractions` replicava toda a árvore hexagonal (`domain/`, `application/ports/`, `adapters/inbound/`, `adapters/outbound/`). Replicar esse padrão para cada novo assunto traria:

- Profundidade excessiva de pacotes e imports longos;
- Duplicação de portas e adaptadores de saída/entrada (como presenters de console e CLIs);
- Mistura de utilitários transversais (como `IntegerMath`) dentro de tópicos específicos.

## Decisão

Adotar uma **Arquitetura Hexagonal Híbrida**, centralizando portas e adaptadores compartilhados na raiz do pacote e mantendo cada tópico enxuto, focado em domínio puro e casos de uso:

```text
src/stem_calc/
├── core/                      # Núcleo genérico (CalculationResult, ports/)
├── adapters/
│   ├── inbound/               # Entradas compartilhadas (ex.: CLI)
│   └── outbound/              # Saídas compartilhadas (ex.: ConsolePresenter)
├── mathematics/
│   └── <area>/
│       ├── <utilitario>.py    # Utilitários puros compartilhados na área
│       └── <topico>/
│           ├── __init__.py    # Fachada pública do tópico
│           ├── domain/        # Value Objects, entidades e operações puras
│           └── application/   # Casos de uso orquestrando domain + core.ports
├── physics/
├── chemistry/
└── computer_science/
```

### Regras de Dependência

As fronteiras são validadas automaticamente em `tests/architecture/test_hexagonal_boundaries.py`:

1. `core` não importa `adapters` nem disciplinas (`mathematics`, `physics`, `chemistry`, `computer_science`).
1. `**/domain` não importa `application` nem `adapters`.
1. `**/application` pode depender de `domain` e `core`, mas não importa `adapters`.
1. Disciplinas e tópicos não duplicam diretórios `adapters/` ou `ports/` locais; reutilizam `stem_calc.core.ports` e `stem_calc.adapters`.
1. `adapters/inbound` atua como *Composition Root*, conectando casos de uso, domínio e adaptadores de saída.

### Template para Novos Módulos

Ao adicionar um novo tópico (ex.: `physics/mechanics/kinematics`):

1. **Domínio (`domain/`)**: crie Value Objects imutáveis e operações/fórmulas puras sem I/O.
1. **Aplicação (`application/`)**: crie casos de uso que retornam `CalculationResult[T]` e recebem `ResultPresenter | None = None`.
1. **Fachada (`__init__.py`)**: reexporte os símbolos públicos do tópico em `__all__`.
1. **CLI (`adapters/inbound/cli.py`)**: registre um subcomando da disciplina/tópico no parser.
1. **Testes**:
   - Unitários em `tests/unit/<disciplina>/<area>/<topico>/` (usando spy/fake para `ResultPresenter`).
   - Integração em `tests/integration/adapters/` cobrindo o comando na CLI.
1. **Roteiro**: adicione a referência em `docs/roteiros/`.

## Consequências

### Positivas

- Imports curtos e ergonômicos via fachadas por tópico.
- Reaproveitamento imediato de `CalculationResult`, `ResultPresenter`, `ConsolePresenter` e CLI.
- Baixo custo de criação para novos tópicos mantendo isolamento estrito de domínio.

### Trade-offs

- Se no futuro um domínio exigir adaptadores altamente específicos (ex.: persistência de banco de dados própria ou cliente HTTP dedicado), a criação de uma porta específica deverá ser registrada em `core/ports/` ou em um novo ADR.
