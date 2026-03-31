import importlib
import os
import threading
import uuid

from app.compiler.codegen import PythonCodeGenerator
from app.compiler.lexer import Lexer
from app.compiler.parser import Parser
from app.compiler.semantic_validator import SemanticValidator

jobs = {}
GENERATED_DIR = "generated"
GENERATED_FILE = os.path.join(GENERATED_DIR, "modelo_generado.py")
GENERATED_INIT = os.path.join(GENERATED_DIR, "__init__.py")


def _asegurar_directorio_generated():
    os.makedirs(GENERATED_DIR, exist_ok=True)

    if not os.path.exists(GENERATED_INIT):
        with open(GENERATED_INIT, "w", encoding="utf-8") as archivo:
            archivo.write("")


def _construir_ast(modelo: str):
    lexer = Lexer(modelo)
    tokens = lexer.tokenizar()

    parser = Parser(tokens)
    ast = parser.parse()

    validator = SemanticValidator()
    validator.validate(ast)

    return ast


def validar_modelo(modelo: str):
    try:
        _construir_ast(modelo)
        return {"valido": True, "errores": []}
    except Exception as e:
        return {"valido": False, "errores": [str(e)]}


def compilar_modelo(modelo: str):
    try:
        ast = _construir_ast(modelo)

        generator = PythonCodeGenerator()
        codigo = generator.generate(ast)

        _asegurar_directorio_generated()
        generator.guardar_codigo(codigo, GENERATED_FILE)

        return {
            "valido": True,
            "codigo_python": codigo,
            "ruta_archivo": GENERATED_FILE,
            "errores": [],
        }
    except Exception as e:
        return {
            "valido": False,
            "codigo_python": None,
            "ruta_archivo": None,
            "errores": [str(e)],
        }


def _recargar_modulos_simulacion():
    importlib.invalidate_caches()

    generated_model = importlib.import_module("generated.modelo_generado")
    importlib.reload(generated_model)

    sequential_module = importlib.import_module("app.simulator.sequential")
    concurrent_module = importlib.import_module("app.simulator.concurrent")

    importlib.reload(sequential_module)
    importlib.reload(concurrent_module)

    return sequential_module, concurrent_module


def _crear_callback_progreso(job_id: str):
    def callback(parcial: dict):
        job = jobs.get(job_id)
        if not job:
            return

        corridas = parcial.get("corridas", 0)
        total = job.get("corridas_totales", 0)

        job["corridas_completadas"] = corridas
        job["avance"] = round((corridas / total) * 100, 2) if total > 0 else 0.0
        job["muestras_parciales"] = parcial.get("muestras", [])

        job["estadisticas_parciales"] = {
            "corridas": corridas,
            "promedio": parcial.get("promedio"),
            "minimo": parcial.get("minimo"),
            "maximo": parcial.get("maximo"),
        }

        if job["estado"] != "simulando":
            job["estado"] = "simulando"

    return callback


def ejecutar_job(
    job_id: str,
    modelo: str,
    modo: str,
    n: int,
    workers: int,
    chunk_size: int,
    semilla: int,
):
    try:
        jobs[job_id]["estado"] = "compilando"

        compilacion = compilar_modelo(modelo)
        if not compilacion["valido"]:
            jobs[job_id]["estado"] = "error"
            jobs[job_id]["error"] = compilacion["errores"][0]
            return

        jobs[job_id]["estado"] = "simulando"

        sequential_module, concurrent_module = _recargar_modulos_simulacion()
        callback = _crear_callback_progreso(job_id)

        if modo == "secuencial":
            simulador = sequential_module.SequentialSimulator()
            resultado = simulador.run(
                n=n,
                semilla=semilla,
                limite_muestras=200,
                block_size=max(1, chunk_size),
                on_progress=callback,
            )
        else:
            simulador = concurrent_module.ConcurrentSimulator()
            resultado = simulador.run(
                n=n,
                workers=workers,
                chunk_size=chunk_size,
                semilla_base=semilla,
                limite_muestras=200,
                limite_muestras_lote=25,
                on_progress=callback,
            )

        jobs[job_id]["estado"] = "terminado"
        jobs[job_id]["resultado"] = resultado
        jobs[job_id]["avance"] = 100.0
        jobs[job_id]["corridas_completadas"] = resultado.get("corridas", n)
        jobs[job_id]["muestras_parciales"] = resultado.get("muestras", [])

        jobs[job_id]["estadisticas_parciales"] = {
            "corridas": resultado.get("corridas"),
            "promedio": resultado.get("promedio"),
            "minimo": resultado.get("minimo"),
            "maximo": resultado.get("maximo"),
        }

    except Exception as e:
        jobs[job_id]["estado"] = "error"
        jobs[job_id]["error"] = str(e)


def iniciar_simulacion(
    modelo: str,
    modo: str,
    n: int,
    workers: int,
    chunk_size: int,
    semilla: int,
):
    job_id = str(uuid.uuid4())

    jobs[job_id] = {
        "estado": "pendiente",
        "resultado": None,
        "error": None,
        "avance": 0.0,
        "corridas_completadas": 0,
        "corridas_totales": n,
        "muestras_parciales": [],
        "estadisticas_parciales": {
            "corridas": 0,
            "promedio": None,
            "minimo": None,
            "maximo": None,
        },
    }

    hilo = threading.Thread(
        target=ejecutar_job,
        args=(job_id, modelo, modo, n, workers, chunk_size, semilla),
        daemon=True,
    )
    hilo.start()

    return {"job_id": job_id, "estado": "pendiente"}