from app.simulator.concurrent import ConcurrentSimulator


def main():
    simulador = ConcurrentSimulator()
    resultado = simulador.run(
        n=1000,
        workers=4,
        chunk_size=250,
        semilla_base=12345,
        limite_muestras=20,
        limite_muestras_lote=10,
    )

    print("Resultado de simulación concurrente:")
    print("Tipo:", resultado["tipo"])
    print("Corridas:", resultado["corridas"])
    print("Promedio:", resultado["promedio"])
    print("Mínimo:", resultado["minimo"])
    print("Máximo:", resultado["maximo"])
    print("Muestras:", resultado["muestras"])


if __name__ == "__main__":
    main()