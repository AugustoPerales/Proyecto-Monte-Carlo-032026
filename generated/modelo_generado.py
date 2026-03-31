import random
import statistics

N_SIMULACIONES_MODELO = 2000

def simular_una_vez(rng):
    a = rng.uniform(0.0, 1.0)
    x = a
    return x

def ejecutar_simulacion(n=None, semilla=12345):
    if n is None:
        n = N_SIMULACIONES_MODELO
    rng = random.Random(semilla)
    resultados = []

    for _ in range(n):
        resultados.append(simular_una_vez(rng))

    resumen = {}
    resumen["promedio"] = statistics.mean(resultados)
    resumen["minimo"] = min(resultados)
    resumen["maximo"] = max(resultados)
    resumen["muestras"] = resultados
    return resumen