import random

from generated.modelo_generado import simular_una_vez


class SequentialSimulator:
    def run(
        self,
        n=None,
        semilla=12345,
        limite_muestras=200,
        block_size=100,
        on_progress=None,
    ):
        if n is None:
            from generated.modelo_generado import N_SIMULACIONES_MODELO
            n = N_SIMULACIONES_MODELO

        if n <= 0:
            raise ValueError("n debe ser mayor que cero")

        if block_size <= 0:
            block_size = 1

        rng = random.Random(semilla)

        corridas = 0
        suma = 0.0
        minimo = None
        maximo = None
        muestras = []

        while corridas < n:
            tamano_bloque = min(block_size, n - corridas)

            for _ in range(tamano_bloque):
                valor = simular_una_vez(rng)
                corridas += 1
                suma += valor

                if minimo is None or valor < minimo:
                    minimo = valor

                if maximo is None or valor > maximo:
                    maximo = valor

                if len(muestras) < limite_muestras:
                    muestras.append(valor)

            parcial = {
                "tipo": "secuencial",
                "corridas": corridas,
                "promedio": suma / corridas if corridas > 0 else None,
                "minimo": minimo,
                "maximo": maximo,
                "muestras": muestras.copy(),
                "avance": round((corridas / n) * 100, 2),
            }

            if on_progress:
                on_progress(parcial)

        return {
            "tipo": "secuencial",
            "corridas": corridas,
            "promedio": suma / corridas if corridas > 0 else None,
            "minimo": minimo,
            "maximo": maximo,
            "muestras": muestras,
        }