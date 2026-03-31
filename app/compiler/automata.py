def es_letra(caracter):
    return caracter.isalpha() or caracter == "_"

def es_digito(caracter):
    return caracter.isdigit()

def es_espacio(caracter):
    return caracter in " \t\n\r"

def es_operador(caracter):
    return caracter in "+-*/="

def es_simbolo_simple(caracter):
    return caracter in "(),;"

PALABRAS_RESERVADAS = {
    "\\sim": "SIM",
    "\\normal": "NORMAL",
    "\\uniforme": "UNIFORME",
    "\\tabla": "TABLA",
    "\\simulaciones": "SIMULACIONES",
    "\\resultados": "RESULTADOS",
    "promedio": "PROMEDIO",
    "minimo": "MINIMO",
    "maximo": "MAXIMO",
}