from app.compiler.ast_nodes import (
    Program,
    RandomVarDecl,
    NormalDist,
    UniformDist,
    TableDist,
    Assignment,
    SimulationConfig,
    ResultsConfig,
    Number,
    Identifier,
    BinaryOp,
    UnaryOp,
)
from app.compiler.errors import SemanticError, SecurityError


class SemanticValidator:
    def __init__(self):
        self.variables_declaradas = set()
        self.variable_objetivo = None
        self.metricas_validas = {"promedio", "minimo", "maximo"}
    def validate(self, ast):
        if not isinstance(ast, Program):
            raise SecurityError("El nodo raíz no es un programa válido")

        self.validar_declaraciones(ast.declaraciones)
        self.validar_asignacion(ast.asignacion)
        self.validar_simulaciones(ast.simulaciones)
        self.validar_resultados(ast.resultados)

        return True
    def validar_declaraciones(self, declaraciones):
        for decl in declaraciones:
            if not isinstance(decl, RandomVarDecl):
                raise SecurityError("Se encontró un nodo no permitido en declaraciones")

            if decl.nombre in self.variables_declaradas:
                raise SemanticError(f"La variable '{decl.nombre}' ya fue declarada")

            self.validar_distribucion(decl.distribucion)
            self.variables_declaradas.add(decl.nombre)
    def validar_distribucion(self, distribucion):
        if isinstance(distribucion, NormalDist):
            self.validar_normal(distribucion)
            return

        if isinstance(distribucion, UniformDist):
            self.validar_uniforme(distribucion)
            return

        if isinstance(distribucion, TableDist):
            self.validar_tabla(distribucion)
            return

        raise SecurityError("Distribución no permitida en el AST")
    def validar_normal(self, dist):
        if dist.desviacion <= 0:
            raise SemanticError(
                f"La desviación estándar debe ser mayor que cero, se recibió {dist.desviacion}"
            )
    def validar_uniforme(self, dist):
        minimo = self.extraer_numero(dist.minimo)
        maximo = self.extraer_numero(dist.maximo)

        if minimo >= maximo:
            raise SemanticError(
                f"En la distribución uniforme el mínimo ({minimo}) debe ser menor que el máximo ({maximo})"
            )
    def extraer_numero(self, nodo):
        if isinstance(nodo, Number):
            return nodo.valor

        raise SecurityError("Se esperaba un nodo numérico")
    def validar_tabla(self, dist):
        if not dist.pares:
            raise SemanticError("La distribución tabular no puede estar vacía")

        suma_probabilidades = 0.0

        for valor, probabilidad in dist.pares:
            if probabilidad < 0 or probabilidad > 1:
                raise SemanticError(
                    f"La probabilidad {probabilidad} no es válida; debe estar entre 0 y 1"
                )

            suma_probabilidades += probabilidad

        tolerancia = 1e-6
        if abs(suma_probabilidades - 1.0) > tolerancia:
            raise SemanticError(
                f"La suma de probabilidades debe ser 1.0, pero se obtuvo {suma_probabilidades}"
            )
    def validar_asignacion(self, asignacion):
        if not isinstance(asignacion, Assignment):
            raise SecurityError("El nodo de asignación no es válido")

        self.variable_objetivo = asignacion.destino
        self.validar_expresion(asignacion.expresion)
    def validar_expresion(self, expr):
        if isinstance(expr, Number):
            return

        if isinstance(expr, Identifier):
            if expr.nombre not in self.variables_declaradas:
                raise SemanticError(
                    f"La variable '{expr.nombre}' fue usada en la expresión pero no fue declarada"
                )
            return

        if isinstance(expr, BinaryOp):
            if expr.operador not in {"+", "-", "*", "/"}:
                raise SecurityError(f"Operador no permitido: {expr.operador}")

            self.validar_expresion(expr.izquierda)
            self.validar_expresion(expr.derecha)
            return

        if isinstance(expr, UnaryOp):
            if expr.operador != "-":
                raise SecurityError(f"Operador unario no permitido: {expr.operador}")

            self.validar_expresion(expr.operando)
            return

        raise SecurityError("Se encontró un nodo de expresión no permitido")
    def validar_simulaciones(self, simulaciones):
        if not isinstance(simulaciones, SimulationConfig):
            raise SecurityError("La configuración de simulaciones no es válida")

        if simulaciones.cantidad <= 0:
            raise SemanticError(
                f"La cantidad de simulaciones debe ser mayor que cero, se recibió {simulaciones.cantidad}"
            )
    def validar_resultados(self, resultados):
        if not isinstance(resultados, ResultsConfig):
            raise SecurityError("La configuración de resultados no es válida")

        if not resultados.metricas:
            raise SemanticError("Debe solicitarse al menos una métrica de salida")

        metricas_vistas = set()

        for metrica in resultados.metricas:
            if metrica not in self.metricas_validas:
                raise SemanticError(f"La métrica '{metrica}' no es válida")

            if metrica in metricas_vistas:
                raise SemanticError(f"La métrica '{metrica}' está repetida")

            metricas_vistas.add(metrica)
      