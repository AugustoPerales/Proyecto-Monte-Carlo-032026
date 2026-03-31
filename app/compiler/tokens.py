from dataclasses import dataclass

@dataclass
class Token:
    tipo: str
    valor: str
    linea: int
    columna: int

TIPOS_TOKEN = {
    "IDENTIFICADOR",
    "NUMERO",
    "SIM",
    "NORMAL",
    "UNIFORME",
    "TABLA",
    "SIMULACIONES",
    "RESULTADOS",
    "PROMEDIO",
    "MINIMO",
    "MAXIMO",
    "IGUAL",
    "MAS",
    "MENOS",
    "MULT",
    "DIV",
    "PAREN_IZQ",
    "PAREN_DER",
    "COMA",
    "PUNTO_Y_COMA",
    "EOF"
}