from app.simulator.sequential import SequentialSimulator

simulador = SequentialSimulator()
resultado = simulador.run(n=100, semilla=12345)

print("Resultado de simulación secuencial:")
print(resultado)