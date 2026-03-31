import importlib
import os
import sys

import pytest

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

    for modulo in ["generated.modelo_generado", "app.simulator.sequential"]:
        if modulo in sys.modules:
            del sys.modules[modulo]

    sequential_module = importlib.import_module("app.simulator.sequential")
    importlib.reload(sequential_module)

    return sequential_module.SequentialSimulator


def test_sequential_devuelve_iteraciones_y_metricas_validas():
    texto = """a \\sim \\uniforme(0,1);
x = a;
\\simulaciones(1000);
\\resultados(promedio,minimo,maximo);
"""

    SequentialSimulator = preparar_modelo_generado(texto)
    simulador = SequentialSimulator()

    resultado = simulador.run(n=1000, semilla=12345, limite_muestras=50, block_size=100)

    assert resultado["tipo"] == "secuencial"
    assert resultado["corridas"] == 1000
    assert 0 <= resultado["minimo"] <= 1
    assert 0 <= resultado["maximo"] <= 1
    assert 0 <= resultado["promedio"] <= 1
    assert len(resultado["muestras"]) <= 50


def test_sequential_es_reproducible_con_la_misma_semilla():
    texto = """a \\sim \\uniforme(0,1);
x = a;
\\simulaciones(500);
\\resultados(promedio,minimo,maximo);
"""

    SequentialSimulator = preparar_modelo_generado(texto)
    simulador = SequentialSimulator()

    r1 = simulador.run(n=500, semilla=12345, limite_muestras=30, block_size=100)
    r2 = simulador.run(n=500, semilla=12345, limite_muestras=30, block_size=100)

    assert r1["corridas"] == r2["corridas"]
    assert r1["promedio"] == r2["promedio"]
    assert r1["minimo"] == r2["minimo"]
    assert r1["maximo"] == r2["maximo"]
    assert r1["muestras"] == r2["muestras"]


def test_sequential_reporta_progreso_por_bloques():
    texto = """a \\sim \\uniforme(0,1);
x = a;
\\simulaciones(500);
\\resultados(promedio,minimo,maximo);
"""

    SequentialSimulator = preparar_modelo_generado(texto)
    simulador = SequentialSimulator()

    parciales = []

    def on_progress(parcial):
        parciales.append(parcial.copy())

    resultado = simulador.run(
        n=500,
        semilla=12345,
        limite_muestras=20,
        block_size=100,
        on_progress=on_progress,
    )

    assert resultado["corridas"] == 500
    assert len(parciales) == 5
    assert parciales[-1]["corridas"] == 500
    assert parciales[-1]["avance"] == 100.0
    assert parciales[-1]["promedio"] is not None


def test_sequential_rechaza_n_no_positivo():
    texto = """a \\sim \\uniforme(0,1);
x = a;
\\simulaciones(100);
\\resultados(promedio);
"""

    SequentialSimulator = preparar_modelo_generado(texto)
    simulador = SequentialSimulator()

    with pytest.raises(ValueError):
        simulador.run(n=0)


def test_sequential_promedio_razonable_en_uniforme():
    texto = """a \\sim \\uniforme(0,1);
x = a;
\\simulaciones(5000);
\\resultados(promedio,minimo,maximo);
"""

    SequentialSimulator = preparar_modelo_generado(texto)
    simulador = SequentialSimulator()

    resultado = simulador.run(n=5000, semilla=12345, limite_muestras=50, block_size=250)

    assert 0.4 <= resultado["promedio"] <= 0.6