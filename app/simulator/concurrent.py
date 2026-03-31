import random
from concurrent.futures import ProcessPoolExecutor, as_completed

from generated.modelo_generado import simular_una_vez
from app.simulator.reducer import reducir_resultados_parciales


def ejecutar_lote(tamano_lote, semilla, limite_muestras_lote=25):
    rng = random.Random(semilla)

    suma = 0.0
    minimo = None
    maximo = None
    muestras = []

    for _ in range(tamano_lote):
        valor = simular_una_vez(rng)
        suma += valor

        if minimo is None or valor < minimo:
            minimo = valor

        if maximo is None or valor > maximo:
            maximo = valor

        if len(muestras) < limite_muestras_lote:
            muestras.append(valor)

    return {
        "corridas": tamano_lote,
        "suma": suma,
        "minimo": minimo,
        "maximo": maximo,
        "muestras": muestras,
    }


class ConcurrentSimulator:
    def construir_lotes(self, n, chunk_size):
        lotes = []
        restantes = n

        while restantes > 0:
            tamano = min(chunk_size, restantes)
            lotes.append(tamano)
            restantes -= tamano

        return lotes

    def run(
        self,
        n,
        workers=4,
        chunk_size=250,
        semilla_base=12345,
        limite_muestras=200,
        limite_muestras_lote=25,
        on_progress=None,
    ):
        if n <= 0:
            raise ValueError("n debe ser mayor que cero")

        if workers <= 0:
            raise ValueError("workers debe ser mayor que cero")

        if chunk_size <= 0:
            raise ValueError("chunk_size debe ser mayor que cero")

        lotes = self.construir_lotes(n, chunk_size)
        resultados_parciales = []

        with ProcessPoolExecutor(max_workers=workers) as executor:
            futures = []

            for idx, tamano_lote in enumerate(lotes):
                semilla = semilla_base + idx
                future = executor.submit(
                    ejecutar_lote,
                    tamano_lote,
                    semilla,
                    limite_muestras_lote,
                )
                futures.append(future)

            for future in as_completed(futures):
                parcial = future.result()
                resultados_parciales.append(parcial)

                resumen_parcial = reducir_resultados_parciales(
                    resultados_parciales,
                    limite_muestras=limite_muestras,
                )
                resumen_parcial["avance"] = round(
                    (resumen_parcial["corridas"] / n) * 100, 2
                )

                if on_progress:
                    on_progress(resumen_parcial)

        resultado_final = reducir_resultados_parciales(
            resultados_parciales,
            limite_muestras=limite_muestras,
        )
        resultado_final["avance"] = 100.0
        return resultado_final