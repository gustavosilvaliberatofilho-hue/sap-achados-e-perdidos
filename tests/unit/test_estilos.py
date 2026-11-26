from pathlib import Path


ESTILOS = Path(__file__).resolve().parents[2] / "src/presentation/static/presentation/estilos.css"


def test_estilos_definem_tokens_e_breakpoint_unico_de_computador():
    # RN18 - ver docs/01-escopo-e-regras.md
    css = ESTILOS.read_text(encoding="utf-8")
    assert "--verde-primario" in css
    assert "--azul-primario" in css
    assert "--vermelho-primario" in css
    assert "--cor-fundo" in css
    assert "@media (min-width: 769px)" in css
    assert "@media (max-width" not in css


def test_estilos_nao_ocultam_elementos_de_contrato():
    # RN02, RN18 - ver docs/01-escopo-e-regras.md
    css = ESTILOS.read_text(encoding="utf-8")
    assert "display: none" not in css
    assert "visibility: hidden" not in css
