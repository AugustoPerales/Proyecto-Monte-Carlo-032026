from app.compiler.tokens import Token
from app.compiler.automata import (
    es_letra,
    es_digito,
    es_espacio,
    PALABRAS_RESERVADAS,
)


class Lexer:
    def __init__(self, texto):
        self.texto = texto
        self.pos = 0
        self.linea = 1
        self.columna = 1

    def caracter_actual(self):
        if self.pos >= len(self.texto):
            return None
        return self.texto[self.pos]

    def avanzar(self):
        actual = self.caracter_actual()
        self.pos += 1

        if actual == "\n":
            self.linea += 1
            self.columna = 1
        else:
            self.columna += 1

    def saltar_espacios(self):
        while self.caracter_actual() is not None and es_espacio(self.caracter_actual()):
            self.avanzar()

    def leer_identificador_o_reservada(self):
        linea_inicio = self.linea
        columna_inicio = self.columna
        valor = ""

        while self.caracter_actual() is not None and (
            es_letra(self.caracter_actual())
            or es_digito(self.caracter_actual())
            or self.caracter_actual() in ["\\", "_"]
        ):
            valor += self.caracter_actual()
            self.avanzar()

        tipo = PALABRAS_RESERVADAS.get(valor, "IDENTIFICADOR")
        return Token(tipo, valor, linea_inicio, columna_inicio)

    def leer_numero(self):
        linea_inicio = self.linea
        columna_inicio = self.columna
        valor = ""
        puntos = 0

        while self.caracter_actual() is not None and (
            es_digito(self.caracter_actual()) or self.caracter_actual() == "."
        ):
            if self.caracter_actual() == ".":
                puntos += 1
                if puntos > 1:
                    raise ValueError(
                        f"Número inválido en línea {self.linea}, columna {self.columna}"
                    )
            valor += self.caracter_actual()
            self.avanzar()

        return Token("NUMERO", valor, linea_inicio, columna_inicio)

    def obtener_siguiente_token(self):
        self.saltar_espacios()

        actual = self.caracter_actual()

        if actual is None:
            return Token("EOF", "", self.linea, self.columna)

        if es_letra(actual) or actual == "\\":
            return self.leer_identificador_o_reservada()

        if es_digito(actual):
            return self.leer_numero()

        linea_inicio = self.linea
        columna_inicio = self.columna

        if actual == "=":
            self.avanzar()
            return Token("IGUAL", "=", linea_inicio, columna_inicio)

        if actual == "+":
            self.avanzar()
            return Token("MAS", "+", linea_inicio, columna_inicio)

        if actual == "-":
            self.avanzar()
            return Token("MENOS", "-", linea_inicio, columna_inicio)

        if actual == "*":
            self.avanzar()
            return Token("MULT", "*", linea_inicio, columna_inicio)

        if actual == "/":
            self.avanzar()
            return Token("DIV", "/", linea_inicio, columna_inicio)

        if actual == "(":
            self.avanzar()
            return Token("PAREN_IZQ", "(", linea_inicio, columna_inicio)

        if actual == ")":
            self.avanzar()
            return Token("PAREN_DER", ")", linea_inicio, columna_inicio)

        if actual == ",":
            self.avanzar()
            return Token("COMA", ",", linea_inicio, columna_inicio)

        if actual == ";":
            self.avanzar()
            return Token("PUNTO_Y_COMA", ";", linea_inicio, columna_inicio)

        raise ValueError(
            f"Carácter no reconocido '{actual}' en línea {self.linea}, columna {self.columna}"
        )

    def tokenizar(self):
        tokens = []

        while True:
            token = self.obtener_siguiente_token()
            tokens.append(token)

            if token.tipo == "EOF":
                break

        return tokens