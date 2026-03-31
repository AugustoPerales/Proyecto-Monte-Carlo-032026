import importlib
import os
import sys

from app.compiler.codegen import PythonCodeGenerator
from app.compiler.lexer import Lexer
from app.compiler.parser import Parser
from app.compiler.semantic_validator import SemanticValidator


def construir_ast(texto: str):
    lexer = Lexer(texto)
    tokens = lexer.tokenizar()
    parser = Parser(tokens)
    ast = parser.parse()

    validator = SemanticValidator()
    validator.validate(ast)

    return ast


def preparar_modelo_generado(texto: str):
    ast = construir_ast(texto)

    generator = PythonCodeGenerator()
    codigo = generator.generate(ast)

    os.makedirs("generated", exist_ok=True)

    init_path = os.path.join("generated", "__init__.py")
    if not os.path.exists(init_path):
        with open(init_path, "w", encoding="utf-8") as f:
            f.write("")

    ruta = os.path.join("generated", "modelo_generado.py")
    generator.guardar_codigo(codigo, ruta)

    importlib.invalidate_caches()

    for modulo in [
        "generated.modelo_generado",
        "app.simulator.sequential",
        "app.simulator.concurrent",
    ]:
        if modulo in sys.modules:
            del sys.modules[modulo]

    sequential_module = importlib.import_module("app.simulator.sequential")
    concurrent_module = importlib.import_module("app.simulator.concurrent")

    importlib.reload(sequential_module)
    importlib.reload(concurrent_module)

    return sequential_module.SequentialSimulator, concurrent_module.ConcurrentSimulator


def test_secuencial_y_concurrente_tienen_mismas_iteraciones():
    texto = """a \\sim \\uniforme(0,1);
x = a;
\\simulaciones(5000);
\\resultados(promedio,minimo,maximo);
"""

    SequentialSimulator, ConcurrentSimulator = preparar_modelo_generado(texto)

    sec = SequentialSimulator().run(
        n=5000,
        semilla=12345,
        limite_muestras=50,
        block_size=250,
    )

    conc = ConcurrentSimulator().run(
        n=5000,
        workers=4,
        chunk_size=1000,
        semilla_base=12345,
        limite_muestras=50,
        limite_muestras_lote=10,
    )

    assert sec["corridas"] == 5000
    assert conc["corridas"] == 5000


def test_secuencial_y_concurrente_dan_resultados_razonables_en_uniforme():
    texto = """a \\sim \\uniforme(0,1);
x = a;
\\simulaciones(5000);
\\resultados(promedio,minimo,maximo);
"""

    SequentialSimulator, ConcurrentSimulator = preparar_modelo_generado(texto)

    sec = SequentialSimulator().run(
        n=5000,
        semilla=12345,
        limite_muestras=50,
        block_size=250,
    )

    conc = ConcurrentSimulator().run(
        n=5000,
        workers=4,
        chunk_size=1000,
        semilla_base=12345,
        limite_muestras=50,
        limite_muestras_lote=10,
    )

    assert 0.4 <= sec["promedio"] <= 0.6
    assert 0.4 <= conc["promedio"] <= 0.6

    assert 0 <= sec["minimo"] <= 1
    assert 0 <= sec["maximo"] <= 1
    assert 0 <= conc["minimo"] <= 1
    assert 0 <= conc["maximo"] <= 1


def test_secuencial_y_concurrente_tienen_promedios_cercanos():
    texto = """a \\sim \\uniforme(0,1);
x = a;
\\simulaciones(10000);
\\resultados(promedio,minimo,maximo);
"""

    SequentialSimulator, ConcurrentSimulator = preparar_modelo_generado(texto)

    sec = SequentialSimulator().run(
        n=10000,
        semilla=12345,
        limite_muestras=50,
        block_size=500,
    )

    conc = ConcurrentSimulator().run(
        n=10000,
        workers=4,
        chunk_size=2500,
        semilla_base=12345,
        limite_muestras=50,
        limite_muestras_lote=10,
    )

    diferencia = abs(sec["promedio"] - conc["promedio"])

    assert diferencia < 0.05


def test_secuencial_y_concurrente_funcionan_con_modelo_mas_complejo():
    texto = """a \\sim \\normal(10, 0.5);
b \\sim \\uniforme(-20,30);
c \\sim \\tabla((10,0.5),(20,0.5));

x = a + b - c;

\\simulaciones(3000);
\\resultados(promedio,minimo,maximo);
"""

    SequentialSimulator, ConcurrentSimulator = preparar_modelo_generado(texto)

    sec = SequentialSimulator().run(
        n=3000,
        semilla=12345,
        limite_muestras=50,
        block_size=200,
    )

    conc = ConcurrentSimulator().run(
        n=3000,
        workers=4,
        chunk_size=750,
        semilla_base=12345,
        limite_muestras=50,
        limite_muestras_lote=10,
    )

    assert sec["corridas"] == 3000
    assert conc["corridas"] == 3000

    assert isinstance(sec["promedio"], float)
    assert isinstance(conc["promedio"], float)

    assert sec["minimo"] <= sec["maximo"]
    assert conc["minimo"] <= conc["maximo"]