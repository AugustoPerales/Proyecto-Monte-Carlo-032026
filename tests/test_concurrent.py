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

    for modulo in ["generated.modelo_generado", "app.simulator.concurrent"]:
        if modulo in sys.modules:
            del sys.modules[modulo]

    concurrent_module = importlib.import_module("app.simulator.concurrent")
    importlib.reload(concurrent_module)

    return concurrent_module.ConcurrentSimulator


def test_concurrent_devuelve_iteraciones_y_metricas_validas():
    texto = """a \\sim \\uniforme(0,1);
x = a;
\\simulaciones(1000);
\\resultados(promedio,minimo,maximo);
"""

    ConcurrentSimulator = preparar_modelo_generado(texto)
    simulador = ConcurrentSimulator()

    resultado = simulador.run(
        n=1000,
        workers=4,
        chunk_size=250,
        semilla_base=12345,
        limite_muestras=50,
        limite_muestras_lote=10,
    )

    assert resultado["tipo"] == "concurrente"
    assert resultado["corridas"] == 1000
    assert 0 <= resultado["minimo"] <= 1
    assert 0 <= resultado["maximo"] <= 1
    assert 0 <= resultado["promedio"] <= 1
    assert len(resultado["muestras"]) <= 50


def test_concurrent_reporta_progreso_por_lotes():
    texto = """a \\sim \\uniforme(0,1);
x = a;
\\simulaciones(1000);
\\resultados(promedio,minimo,maximo);
"""

    ConcurrentSimulator = preparar_modelo_generado(texto)
    simulador = ConcurrentSimulator()

    parciales = []

    def on_progress(parcial):
        parciales.append(parcial.copy())

    resultado = simulador.run(
        n=1000,
        workers=4,
        chunk_size=250,
        semilla_base=12345,
        limite_muestras=40,
        limite_muestras_lote=10,
        on_progress=on_progress,
    )

    assert resultado["corridas"] == 1000
    assert len(parciales) == 4
    assert parciales[-1]["corridas"] == 1000
    assert parciales[-1]["avance"] == 100.0
    assert parciales[-1]["promedio"] is not None


def test_concurrent_rechaza_n_no_positivo():
    texto = """a \\sim \\uniforme(0,1);
x = a;
\\simulaciones(100);
\\resultados(promedio);
"""

    ConcurrentSimulator = preparar_modelo_generado(texto)
    simulador = ConcurrentSimulator()

    with pytest.raises(ValueError):
        simulador.run(n=0, workers=2, chunk_size=50)


def test_concurrent_rechaza_workers_no_positivo():
    texto = """a \\sim \\uniforme(0,1);
x = a;
\\simulaciones(100);
\\resultados(promedio);
"""

    ConcurrentSimulator = preparar_modelo_generado(texto)
    simulador = ConcurrentSimulator()

    with pytest.raises(ValueError):
        simulador.run(n=100, workers=0, chunk_size=50)


def test_concurrent_rechaza_chunk_size_no_positivo():
    texto = """a \\sim \\uniforme(0,1);
x = a;
\\simulaciones(100);
\\resultados(promedio);
"""

    ConcurrentSimulator = preparar_modelo_generado(texto)
    simulador = ConcurrentSimulator()

    with pytest.raises(ValueError):
        simulador.run(n=100, workers=2, chunk_size=0)


def test_concurrent_promedio_razonable_en_uniforme():
    texto = """a \\sim \\uniforme(0,1);
x = a;
\\simulaciones(5000);
\\resultados(promedio,minimo,maximo);
"""

    ConcurrentSimulator = preparar_modelo_generado(texto)
    simulador = ConcurrentSimulator()

    resultado = simulador.run(
        n=5000,
        workers=4,
        chunk_size=1000,
        semilla_base=12345,
        limite_muestras=50,
        limite_muestras_lote=10,
    )

    assert 0.4 <= resultado["promedio"] <= 0.6