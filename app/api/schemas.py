from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel, Field


class ModelRequest(BaseModel):
    modelo: str


class ValidateResponse(BaseModel):
    valido: bool
    errores: List[str] = Field(default_factory=list)


class CompileResponse(BaseModel):
    valido: bool
    codigo_python: Optional[str] = None
    ruta_archivo: Optional[str] = None
    errores: List[str] = Field(default_factory=list)


class SimulationRequest(BaseModel):
    modelo: str
    modo: Literal["secuencial", "concurrente"] = "secuencial"
    n: int = 1000
    workers: int = 4
    chunk_size: int = 250
    semilla: int = 12345


class SimulationStartResponse(BaseModel):
    job_id: str
    estado: str


class JobStatusResponse(BaseModel):
    job_id: str
    estado: str
    detalle: Optional[str] = None
    avance: Optional[float] = None
    corridas_completadas: Optional[int] = None
    corridas_totales: Optional[int] = None
    muestras_parciales: Optional[List[float]] = None
    estadisticas_parciales: Optional[Dict[str, Any]] = None


class SimulationResultResponse(BaseModel):
    job_id: str
    estado: str
    resultado: Optional[Dict[str, Any]] = None
    error: Optional[str] = None