import pytest

from app.compiler.lexer import Lexer


def test_lexer_reconoce_tokens_validos():
    texto = """a \\sim \\normal(10, 0.5);
x = a;
\\simulaciones(1000);
\\resultados(promedio);
"""

    lexer = Lexer(texto)
    tokens = lexer.tokenizar()

    tipos = [token.tipo for token in tokens]

    assert "IDENTIFICADOR" in tipos
    assert "SIM" in tipos
    assert "NORMAL" in tipos
    assert "NUMERO" in tipos
    assert "PUNTO_Y_COMA" in tipos
    assert tipos[-1] == "EOF"


def test_lexer_detecta_caracter_invalido():
    texto = """a \\sim \\normal(10, 0.5);
@
"""

    lexer = Lexer(texto)

    with pytest.raises(ValueError):
        lexer.tokenizar()


def test_lexer_reconoce_resultados_y_simulaciones():
    texto = """a \\sim \\normal(10, 1);
x = a;
\\simulaciones(500);
\\resultados(promedio,minimo,maximo);
"""

    lexer = Lexer(texto)
    tokens = lexer.tokenizar()
    tipos = [token.tipo for token in tokens]

    assert "SIMULACIONES" in tipos
    assert "RESULTADOS" in tipos
    assert "PROMEDIO" in tipos
    assert "MINIMO" in tipos
    assert "MAXIMO" in tipos