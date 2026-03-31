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


class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    def token_actual(self):
        if self.pos >= len(self.tokens):
            return self.tokens[-1]
        return self.tokens[self.pos]

    def avanzar(self):
        self.pos += 1

    def consumir(self, tipo_esperado):
        token = self.token_actual()

        if token.tipo != tipo_esperado:
            raise SyntaxError(
                f"Se esperaba {tipo_esperado}, pero se encontró {token.tipo} "
                f"en línea {token.linea}, columna {token.columna}"
            )

        self.avanzar()
        return token

    def parse(self):
        declaraciones = self.parse_declaraciones()
        asignacion = self.parse_asignacion()
        simulaciones = self.parse_simulaciones()
        resultados = self.parse_resultados()
        self.consumir("EOF")

        return Program(
            declaraciones=declaraciones,
            asignacion=asignacion,
            simulaciones=simulaciones,
            resultados=resultados,
        )

    def parse_declaraciones(self):
        declaraciones = []

        while self.token_actual().tipo == "IDENTIFICADOR":
            if self.pos + 1 < len(self.tokens) and self.tokens[self.pos + 1].tipo == "SIM":
                declaraciones.append(self.parse_declaracion())
            else:
                break

        if not declaraciones:
            token = self.token_actual()
            raise SyntaxError(
                f"Se esperaba al menos una declaración en línea {token.linea}, columna {token.columna}"
            )

        return declaraciones

    def parse_declaracion(self):
        nombre = self.consumir("IDENTIFICADOR").valor
        self.consumir("SIM")
        distribucion = self.parse_distribucion()
        self.consumir("PUNTO_Y_COMA")

        return RandomVarDecl(nombre=nombre, distribucion=distribucion)

    def parse_distribucion(self):
        token = self.token_actual()

        if token.tipo == "NORMAL":
            return self.parse_normal()

        if token.tipo == "UNIFORME":
            return self.parse_uniforme()

        if token.tipo == "TABLA":
            return self.parse_tabla()

        raise SyntaxError(
            f"Distribución no válida en línea {token.linea}, columna {token.columna}"
        )

    def parse_numero_con_signo(self):
        if self.token_actual().tipo == "MENOS":
            self.consumir("MENOS")
            numero = float(self.consumir("NUMERO").valor)
            return Number(valor=-numero)

        numero = float(self.consumir("NUMERO").valor)
        return Number(valor=numero)

    def parse_normal(self):
        self.consumir("NORMAL")
        self.consumir("PAREN_IZQ")
        media = self.parse_numero_con_signo().valor
        self.consumir("COMA")
        desviacion = self.parse_numero_con_signo().valor
        self.consumir("PAREN_DER")

        return NormalDist(media=media, desviacion=desviacion)

    def parse_uniforme(self):
        self.consumir("UNIFORME")
        self.consumir("PAREN_IZQ")
        minimo = self.parse_numero_con_signo()
        self.consumir("COMA")
        maximo = self.parse_numero_con_signo()
        self.consumir("PAREN_DER")

        return UniformDist(minimo=minimo, maximo=maximo)

    def parse_tabla(self):
        self.consumir("TABLA")
        self.consumir("PAREN_IZQ")
        pares = self.parse_lista_pares()
        self.consumir("PAREN_DER")

        return TableDist(pares=pares)

    def parse_lista_pares(self):
        pares = [self.parse_par()]

        while self.token_actual().tipo == "COMA":
            self.consumir("COMA")
            pares.append(self.parse_par())

        return pares

    def parse_par(self):
        self.consumir("PAREN_IZQ")
        valor = self.parse_numero_con_signo().valor
        self.consumir("COMA")
        probabilidad = self.parse_numero_con_signo().valor
        self.consumir("PAREN_DER")

        return (valor, probabilidad)

    def parse_asignacion(self):
        destino = self.consumir("IDENTIFICADOR").valor
        self.consumir("IGUAL")
        expresion = self.parse_expresion()
        self.consumir("PUNTO_Y_COMA")

        return Assignment(destino=destino, expresion=expresion)

    def parse_expresion(self):
        izquierda = self.parse_termino()

        while self.token_actual().tipo in ("MAS", "MENOS"):
            operador = self.token_actual().valor
            self.avanzar()
            derecha = self.parse_termino()
            izquierda = BinaryOp(izquierda=izquierda, operador=operador, derecha=derecha)

        return izquierda

    def parse_termino(self):
        izquierda = self.parse_factor()

        while self.token_actual().tipo in ("MULT", "DIV"):
            operador = self.token_actual().valor
            self.avanzar()
            derecha = self.parse_factor()
            izquierda = BinaryOp(izquierda=izquierda, operador=operador, derecha=derecha)

        return izquierda

    def parse_factor(self):
        token = self.token_actual()

        if token.tipo == "NUMERO":
            self.avanzar()
            return Number(valor=float(token.valor))

        if token.tipo == "IDENTIFICADOR":
            self.avanzar()
            return Identifier(nombre=token.valor)

        if token.tipo == "MENOS":
            self.consumir("MENOS")
            operando = self.parse_factor()
            return UnaryOp(operador="-", operando=operando)

        if token.tipo == "PAREN_IZQ":
            self.consumir("PAREN_IZQ")
            expr = self.parse_expresion()
            self.consumir("PAREN_DER")
            return expr

        raise SyntaxError(
            f"Factor no válido en línea {token.linea}, columna {token.columna}"
        )

    def parse_simulaciones(self):
        self.consumir("SIMULACIONES")
        self.consumir("PAREN_IZQ")
        cantidad = int(self.consumir("NUMERO").valor)
        self.consumir("PAREN_DER")
        self.consumir("PUNTO_Y_COMA")

        return SimulationConfig(cantidad=cantidad)

    def parse_resultados(self):
        self.consumir("RESULTADOS")
        self.consumir("PAREN_IZQ")
        metricas = self.parse_lista_resultados()
        self.consumir("PAREN_DER")
        self.consumir("PUNTO_Y_COMA")

        return ResultsConfig(metricas=metricas)

    def parse_lista_resultados(self):
        metricas = [self.parse_resultado()]

        while self.token_actual().tipo == "COMA":
            self.consumir("COMA")
            metricas.append(self.parse_resultado())

        return metricas

    def parse_resultado(self):
        token = self.token_actual()

        if token.tipo in ("PROMEDIO", "MINIMO", "MAXIMO"):
            self.avanzar()
            return token.valor

        raise SyntaxError(
            f"Resultado no válido en línea {token.linea}, columna {token.columna}"
        )