from app.compiler.lexer import Lexer
from app.compiler.parser import Parser
from app.compiler.semantic_validator import SemanticValidator
from app.compiler.codegen import PythonCodeGenerator


def construir_ast(texto: str):
    lexer = Lexer(texto)
    tokens = lexer.tokenizar()
    parser = Parser(tokens)
    ast = parser.parse()

    validator = SemanticValidator()
    validator.validate(ast)

    return ast


def generar_codigo(texto: str):
    ast = construir_ast(texto)
    generator = PythonCodeGenerator()
    return generator.generate(ast)


def test_codegen_genera_codigo_python_valido():
    texto = """a \\sim \\normal(10, 0.5);
b \\sim \\uniforme(-20,30);
c \\sim \\tabla((10,0.5),(20,0.5));

x = a + b - c;

\\simulaciones(1000);
\\resultados(promedio,minimo,maximo);
"""

    codigo = generar_codigo(texto)

    assert isinstance(codigo, str)
    assert len(codigo) > 0

    # Verifica que el código generado sea Python sintácticamente válido
    compile(codigo, "<codigo_generado>", "exec")


def test_codegen_incluye_imports_y_funciones_esperadas():
    texto = """a \\sim \\normal(10, 1);
x = a;
\\simulaciones(500);
\\resultados(promedio);
"""

    codigo = generar_codigo(texto)

    assert "import random" in codigo
    assert "import statistics" in codigo
    assert "def simular_una_vez(rng):" in codigo
    assert "def ejecutar_simulacion" in codigo


def test_codegen_traduce_distribucion_normal():
    texto = """a \\sim \\normal(10, 0.5);
x = a;
\\simulaciones(100);
\\resultados(promedio);
"""

    codigo = generar_codigo(texto)

    assert "rng.normalvariate(10.0, 0.5)" in codigo


def test_codegen_traduce_distribucion_uniforme():
    texto = """a \\sim \\uniforme(-20,30);
x = a;
\\simulaciones(100);
\\resultados(promedio);
"""

    codigo = generar_codigo(texto)

    assert "rng.uniform(-20.0, 30.0)" in codigo


def test_codegen_traduce_distribucion_tabla():
    texto = """a \\sim \\tabla((10,0.5),(15,0.3),(20,0.2));
x = a;
\\simulaciones(100);
\\resultados(promedio);
"""

    codigo = generar_codigo(texto)

    assert "rng.choices([10.0, 15.0, 20.0], weights=[0.5, 0.3, 0.2], k=1)[0]" in codigo


def test_codegen_traduce_expresion_aritmetica():
    texto = """a \\sim \\normal(10, 1);
b \\sim \\uniforme(1,5);

x = (a + b) - 2;

\\simulaciones(100);
\\resultados(promedio);
"""

    codigo = generar_codigo(texto)

    assert "x = ((a + b) - 2.0)" in codigo or "x = (((a + b) - 2.0))" in codigo or "x = ((a + b) - 2)" in codigo


def test_codegen_incluye_constante_de_simulaciones():
    texto = """a \\sim \\normal(10, 1);
x = a;
\\simulaciones(1234);
\\resultados(promedio);
"""

    codigo = generar_codigo(texto)

    assert "N_SIMULACIONES_MODELO = 1234" in codigo


def test_codegen_incluye_metricas_solicitadas():
    texto = """a \\sim \\normal(10, 1);
x = a;
\\simulaciones(100);
\\resultados(promedio,minimo,maximo);
"""

    codigo = generar_codigo(texto)

    assert 'resumen["promedio"]' in codigo
    assert 'resumen["minimo"]' in codigo
    assert 'resumen["maximo"]' in codigo