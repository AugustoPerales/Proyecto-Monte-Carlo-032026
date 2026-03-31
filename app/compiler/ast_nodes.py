from dataclasses import dataclass
from typing import List


@dataclass
class Program:
    declaraciones: list
    asignacion: object
    simulaciones: object
    resultados: object


@dataclass
class RandomVarDecl:
    nombre: str
    distribucion: object


@dataclass
class NormalDist:
    media: float
    desviacion: float


@dataclass
class UniformDist:
    minimo: object
    maximo: object


@dataclass
class TableDist:
    pares: List[tuple]


@dataclass
class Assignment:
    destino: str
    expresion: object


@dataclass
class SimulationConfig:
    cantidad: int


@dataclass
class ResultsConfig:
    metricas: list


@dataclass
class Number:
    valor: float


@dataclass
class Identifier:
    nombre: str


@dataclass
class BinaryOp:
    izquierda: object
    operador: str
    derecha: object


@dataclass
class UnaryOp:
    operador: str
    operando: object