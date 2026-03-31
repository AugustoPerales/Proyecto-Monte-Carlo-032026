import pytest

from app.compiler.lexer import Lexer
from app.compiler.parser import Parser
from app.compiler.ast_nodes import Program, RandomVarDecl, Assignment, SimulationConfig, ResultsConfig


def construir_ast(texto: str):
    lexer = Lexer(texto)
    tokens = lexer.tokenizar()
    parser = Parser(tokens)
    return parser.parse()


def test_parser_construye_programa_valido():
    texto = """a \\sim \\normal(10, 0.5);
b \\sim \\uniforme(-20,30);

x = a + b;

\\simulaciones(1000);
\\resultados(promedio,minimo,maximo);
"""

    ast = construir_ast(texto)

    assert isinstance(ast, Program)
    assert len(ast.declaraciones) == 2
    assert isinstance(ast.declaraciones[0], RandomVarDecl)
    assert isinstance(ast.asignacion, Assignment)
    assert isinstance(ast.simulaciones, SimulationConfig)
    assert isinstance(ast.resultados, ResultsConfig)


def test_parser_falla_si_falta_punto_y_coma():
    texto = """a \\sim \\normal(10, 0.5)
x = a;
\\simulaciones(1000);
\\resultados(promedio);
"""

    with pytest.raises(SyntaxError):
        construir_ast(texto)


def test_parser_falla_si_falta_parentesis():
    texto = """a \\sim \\normal(10, 0.5;
x = a;
\\simulaciones(1000);
\\resultados(promedio);
"""

    with pytest.raises(SyntaxError):
        construir_ast(texto)


def test_parser_falla_si_resultados_esta_mal_escrito():
    texto = """a \\sim \\normal(10, 0.5);
x = a;
\\simulaciones(1000);
\\resultado(promedio);
"""

    with pytest.raises(SyntaxError):
        construir_ast(texto)


def test_parser_acepta_expresion_con_operadores():
    texto = """a \\sim \\normal(10, 1);
b \\sim \\tabla((10,0.5),(20,0.5));
c \\sim \\uniforme(1,5);

x = (a + b) - c * 2;

\\simulaciones(500);
\\resultados(promedio,maximo);
"""

    ast = construir_ast(texto)

    assert isinstance(ast, Program)
    assert ast.asignacion.destino == "x"
    assert len(ast.declaraciones) == 3


def test_parser_acepta_numero_negativo_en_uniforme():
    texto = """a \\sim \\uniforme(-20,30);
x = a;
\\simulaciones(100);
\\resultados(promedio);
"""

    ast = construir_ast(texto)

    assert isinstance(ast, Program)
    assert len(ast.declaraciones) == 1