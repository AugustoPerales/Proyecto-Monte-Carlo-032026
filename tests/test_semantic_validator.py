import pytest

from app.compiler.lexer import Lexer
from app.compiler.parser import Parser
from app.compiler.semantic_validator import SemanticValidator
from app.compiler.errors import SemanticError, SecurityError


def construir_ast(texto: str):
    lexer = Lexer(texto)
    tokens = lexer.tokenizar()
    parser = Parser(tokens)
    return parser.parse()


def validar(texto: str):
    ast = construir_ast(texto)
    validator = SemanticValidator()
    return validator.validate(ast)


def test_validador_acepta_modelo_valido():
    texto = """a \\sim \\normal(10, 1);
b \\sim \\uniforme(-5,20);
c \\sim \\tabla((10,0.5),(20,0.3),(30,0.2));

x = a + b - c;

\\simulaciones(1000);
\\resultados(promedio,minimo,maximo);
"""

    resultado = validar(texto)
    assert resultado is True


def test_validador_rechaza_sigma_negativa():
    texto = """a \\sim \\normal(10, -2);
x = a;
\\simulaciones(1000);
\\resultados(promedio);
"""

    with pytest.raises(SemanticError):
        validar(texto)


def test_validador_rechaza_uniforme_con_minimo_mayor_o_igual():
    texto = """a \\sim \\uniforme(8,3);
x = a;
\\simulaciones(1000);
\\resultados(promedio);
"""

    with pytest.raises(SemanticError):
        validar(texto)


def test_validador_rechaza_tabla_con_probabilidad_fuera_de_rango():
    texto = """a \\sim \\tabla((10,1.2),(20,-0.2));
x = a;
\\simulaciones(1000);
\\resultados(promedio);
"""

    with pytest.raises(SemanticError):
        validar(texto)


def test_validador_rechaza_tabla_cuya_suma_no_es_uno():
    texto = """a \\sim \\tabla((10,0.5),(20,0.5),(30,0.5));
x = a;
\\simulaciones(1000);
\\resultados(promedio);
"""

    with pytest.raises(SemanticError):
        validar(texto)


def test_validador_rechaza_variable_no_declarada_en_expresion():
    texto = """a \\sim \\normal(10, 1);
x = a + z;
\\simulaciones(1000);
\\resultados(promedio);
"""

    with pytest.raises(SemanticError):
        validar(texto)


def test_validador_rechaza_declaracion_duplicada():
    texto = """a \\sim \\normal(10, 1);
a \\sim \\uniforme(0,1);

x = a;
\\simulaciones(1000);
\\resultados(promedio);
"""

    with pytest.raises(SemanticError):
        validar(texto)


def test_validador_rechaza_simulaciones_menor_o_igual_a_cero():
    texto = """a \\sim \\normal(10, 1);
x = a;
\\simulaciones(0);
\\resultados(promedio);
"""

    with pytest.raises(SemanticError):
        validar(texto)


def test_validador_acepta_metricas_validas():
    texto = """a \\sim \\normal(10, 1);
x = a;
\\simulaciones(1000);
\\resultados(promedio,minimo,maximo);
"""

    resultado = validar(texto)
    assert resultado is True


def test_validador_rechaza_metricas_repetidas():
    texto = """a \\sim \\normal(10, 1);
x = a;
\\simulaciones(1000);
\\resultados(promedio,promedio);
"""

    with pytest.raises(SemanticError):
        validar(texto)


def test_validador_rechaza_nodo_raiz_invalido():
    validator = SemanticValidator()

    with pytest.raises(SecurityError):
        validator.validate("esto no es un AST")