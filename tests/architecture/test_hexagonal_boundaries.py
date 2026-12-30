import ast
from pathlib import Path

SRC_ROOT = Path(__file__).resolve().parents[2] / "src" / "stem_calc"
DISCIPLINES = {"mathematics", "physics", "chemistry", "computer_science"}


def _iter_imported_modules(py_file: Path) -> list[tuple[str, set[str]]]:
    tree = ast.parse(py_file.read_text(encoding="utf-8"))
    imports: list[tuple[str, set[str]]] = []

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                imports.append((alias.name, set(alias.name.split("."))))
        elif isinstance(node, ast.ImportFrom):
            parts = set(node.module.split(".")) if node.module else set()
            parts.update(alias.name for alias in node.names)
            label = f"{'.' * node.level}{node.module or ''}"
            imports.append((label, parts))

    return imports


def _assert_dir_does_not_import(
    target_dir: Path, layer_name: str, forbidden: set[str]
) -> None:
    for py_file in target_dir.rglob("*.py"):
        for label, parts in _iter_imported_modules(py_file):
            violated = forbidden & parts
            assert not violated, (
                f"Violação hexagonal em {py_file}: "
                f"camada '{layer_name}' importou {sorted(violated)} via '{label}'"
            )


def _assert_layer_boundaries(layer_name: str, forbidden: set[str]) -> None:
    layer_dirs = [p for p in SRC_ROOT.rglob(layer_name) if p.is_dir()]
    assert layer_dirs, f"Nenhum diretório '{layer_name}' encontrado em {SRC_ROOT}"

    for layer_dir in layer_dirs:
        _assert_dir_does_not_import(layer_dir, layer_name, forbidden)


def test_core_does_not_import_adapters_or_disciplines() -> None:
    core_dir = SRC_ROOT / "core"
    assert core_dir.is_dir()
    _assert_dir_does_not_import(core_dir, "core", {"adapters", *DISCIPLINES})


def test_domain_does_not_import_application_or_adapters() -> None:
    _assert_layer_boundaries("domain", {"application", "adapters"})


def test_application_does_not_import_adapters() -> None:
    _assert_layer_boundaries("application", {"adapters"})


def test_disciplines_do_not_duplicate_global_adapters_or_ports() -> None:
    for discipline in sorted(DISCIPLINES):
        discipline_dir = SRC_ROOT / discipline
        if not discipline_dir.is_dir():
            continue
        for forbidden_dir in ("adapters", "ports"):
            duplicated = [p for p in discipline_dir.rglob(forbidden_dir) if p.is_dir()]
            assert not duplicated, (
                f"Diretório '{forbidden_dir}' duplicado em {duplicated}. "
                "Use 'stem_calc.core.ports' e 'stem_calc.adapters' (ADR-0001)."
            )
