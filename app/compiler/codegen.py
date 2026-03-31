from app.compiler.ast_nodes import (
    NormalDist,
    UniformDist,
    TableDist,
    Number,
    Identifier,
    BinaryOp,
    UnaryOp,
)


class PythonCodeGenerator:
    def __init__(self):
        self.lineas = []

    def agregar_linea(self, linea=""):
        self.lineas.append(linea)

    def generate(self, ast):
        self.lineas = []

        self.generar_imports()
        self.agregar_linea()
        self.agregar_linea(f"N_SIMULACIONES_MODELO = {ast.simulaciones.cantidad}")
        self.agregar_linea()
        self.generar_funcion_simular_una_vez(ast)
        self.agregar_linea()
        self.generar_funcion_ejecutar(ast)

        return "\n".join(self.lineas)

    def generar_imports(self):
        self.agregar_linea("import random")
        self.agregar_linea("import statistics")

    def generar_funcion_simular_una_vez(self, ast):
        self.agregar_linea("def simular_una_vez(rng):")

        for declaracion in ast.declaraciones:
            linea = self.traducir_declaracion(declaracion)
            self.agregar_linea(f"    {linea}")

        linea_asignacion = self.traducir_asignacion(ast.asignacion)
        self.agregar_linea(f"    {linea_asignacion}")
        self.agregar_linea(f"    return {ast.asignacion.destino}")

    def traducir_declaracion(self, declaracion):
        nombre = declaracion.nombre
        distribucion = declaracion.distribucion

        if isinstance(distribucion, NormalDist):
            return (
                f"{nombre} = rng.normalvariate("
                f"{distribucion.media}, {distribucion.desviacion})"
            )

        if isinstance(distribucion, UniformDist):
            minimo = self.traducir_expresion(distribucion.minimo)
            maximo = self.traducir_expresion(distribucion.maximo)
            return f"{nombre} = rng.uniform({minimo}, {maximo})"

        if isinstance(distribucion, TableDist):
            valores = [str(valor) for valor, _ in distribucion.pares]
            probabilidades = [str(prob) for _, prob in distribucion.pares]

            lista_valores = "[" + ", ".join(valores) + "]"
            lista_pesos = "[" + ", ".join(probabilidades) + "]"

            return (
                f"{nombre} = rng.choices("
                f"{lista_valores}, weights={lista_pesos}, k=1)[0]"
            )

        raise ValueError("Distribución no soportada en la traducción")

    def traducir_asignacion(self, asignacion):
        expr = self.traducir_expresion(asignacion.expresion)
        return f"{asignacion.destino} = {expr}"

    def traducir_expresion(self, expr):
        if isinstance(expr, Number):
            return str(expr.valor)

        if isinstance(expr, Identifier):
            return expr.nombre

        if isinstance(expr, BinaryOp):
            izquierda = self.traducir_expresion(expr.izquierda)
            derecha = self.traducir_expresion(expr.derecha)
            return f"({izquierda} {expr.operador} {derecha})"

        if isinstance(expr, UnaryOp):
            operando = self.traducir_expresion(expr.operando)
            return f"({expr.operador}{operando})"

        raise ValueError("Expresión no soportada en la traducción")

    def generar_funcion_ejecutar(self, ast):
        metricas = ast.resultados.metricas

        self.agregar_linea("def ejecutar_simulacion(n=None, semilla=12345):")
        self.agregar_linea("    if n is None:")
        self.agregar_linea("        n = N_SIMULACIONES_MODELO")
        self.agregar_linea("    rng = random.Random(semilla)")
        self.agregar_linea("    resultados = []")
        self.agregar_linea()
        self.agregar_linea("    for _ in range(n):")
        self.agregar_linea("        resultados.append(simular_una_vez(rng))")
        self.agregar_linea()
        self.agregar_linea("    resumen = {}")

        if "promedio" in metricas:
            self.agregar_linea('    resumen["promedio"] = statistics.mean(resultados)')

        if "minimo" in metricas:
            self.agregar_linea('    resumen["minimo"] = min(resultados)')

        if "maximo" in metricas:
            self.agregar_linea('    resumen["maximo"] = max(resultados)')

        self.agregar_linea('    resumen["muestras"] = resultados')
        self.agregar_linea("    return resumen")

    def guardar_codigo(self, codigo, ruta_salida):
        with open(ruta_salida, "w", encoding="utf-8") as archivo:
            archivo.write(codigo)