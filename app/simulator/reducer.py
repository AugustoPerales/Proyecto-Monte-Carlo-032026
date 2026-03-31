def reducir_resultados_parciales(resultados_parciales, limite_muestras=200):
    total_corridas = 0
    suma_total = 0.0
    minimo_global = None
    maximo_global = None
    muestras = []

    for parcial in resultados_parciales:
        total_corridas += parcial["corridas"]
        suma_total += parcial["suma"]

        if minimo_global is None or parcial["minimo"] < minimo_global:
            minimo_global = parcial["minimo"]

        if maximo_global is None or parcial["maximo"] > maximo_global:
            maximo_global = parcial["maximo"]

        espacio_restante = limite_muestras - len(muestras)
        if espacio_restante > 0:
            muestras.extend(parcial["muestras"][:espacio_restante])

    promedio_global = suma_total / total_corridas if total_corridas > 0 else None

    return {
        "tipo": "concurrente",
        "corridas": total_corridas,
        "promedio": promedio_global,
        "minimo": minimo_global,
        "maximo": maximo_global,
        "muestras": muestras,
    }