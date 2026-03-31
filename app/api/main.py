from fastapi import FastAPI

from app.api.routes import router

app = FastAPI(
    title="Servicio de compilación y simulación Monte Carlo",
    version="1.0.0",
    description="API para validar, compilar y simular modelos Monte Carlo escritos en un DSL.",
)

app.include_router(router)