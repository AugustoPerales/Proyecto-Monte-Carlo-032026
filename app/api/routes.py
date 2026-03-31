from fastapi import APIRouter

from app.api.schemas import (
    CompileResponse,
    JobStatusResponse,
    ModelRequest,
    SimulationRequest,
    SimulationResultResponse,
    SimulationStartResponse,
    ValidateResponse,
)
from app.api.services import compilar_modelo, iniciar_simulacion, jobs, validar_modelo

router = APIRouter()


@router.get("/")
def root():
    return {
        "mensaje": "Servicio de compilación y simulación Monte Carlo activo"
    }


@router.post("/validar", response_model=ValidateResponse)
def validar(req: ModelRequest):
    return validar_modelo(req.modelo)


@router.post("/compilar", response_model=CompileResponse)
def compilar(req: ModelRequest):
    return compilar_modelo(req.modelo)


@router.post("/simular", response_model=SimulationStartResponse)
def simular(req: SimulationRequest):
    return iniciar_simulacion(
        modelo=req.modelo,
        modo=req.modo,
        n=req.n,
        workers=req.workers,
        chunk_size=req.chunk_size,
        semilla=req.semilla,
    )


@router.get("/estado/{job_id}", response_model=JobStatusResponse)
def estado(job_id: str):
    job = jobs.get(job_id)

    if not job:
        return {
            "job_id": job_id,
            "estado": "no_encontrado",
            "detalle": "Job inexistente",
            "avance": None,
            "corridas_completadas": None,
            "corridas_totales": None,
            "muestras_parciales": None,
            "estadisticas_parciales": None,
        }

    return {
        "job_id": job_id,
        "estado": job["estado"],
        "detalle": job.get("error"),
        "avance": job.get("avance"),
        "corridas_completadas": job.get("corridas_completadas"),
        "corridas_totales": job.get("corridas_totales"),
        "muestras_parciales": job.get("muestras_parciales"),
        "estadisticas_parciales": job.get("estadisticas_parciales"),
    }


@router.get("/resultado/{job_id}", response_model=SimulationResultResponse)
def resultado(job_id: str):
    job = jobs.get(job_id)

    if not job:
        return {
            "job_id": job_id,
            "estado": "no_encontrado",
            "resultado": None,
            "error": "Job inexistente",
        }

    return {
        "job_id": job_id,
        "estado": job["estado"],
        "resultado": job.get("resultado"),
        "error": job.get("error"),
    }