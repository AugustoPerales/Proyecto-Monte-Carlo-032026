import time

from fastapi.testclient import TestClient

from app.api.main import app
from app.api.services import jobs


client = TestClient(app)


def esperar_job(job_id: str, timeout=15):
    inicio = time.time()

    while time.time() - inicio < timeout:
        response = client.get(f"/estado/{job_id}")
        assert response.status_code == 200

        data = response.json()
        estado = data["estado"]

        if estado in ("terminado", "error", "no_encontrado"):
            return data

        time.sleep(0.2)

    raise TimeoutError(f"El job {job_id} no terminó dentro del tiempo esperado")


def test_api_validar_modelo_valido():
    jobs.clear()

    modelo = """a \\sim \\normal(10, 0.5);
x = a;
\\simulaciones(1000);
\\resultados(promedio);
"""

    response = client.post("/validar", json={"modelo": modelo})
    assert response.status_code == 200

    data = response.json()
    assert data["valido"] is True
    assert data["errores"] == []


def test_api_validar_modelo_invalido():
    jobs.clear()

    modelo = """a \\sim \\normal(10, 0.5)
x = a;
\\simulaciones(1000);
\\resultados(promedio);
"""

    response = client.post("/validar", json={"modelo": modelo})
    assert response.status_code == 200

    data = response.json()
    assert data["valido"] is False
    assert len(data["errores"]) > 0


def test_api_compilar_modelo_valido():
    jobs.clear()

    modelo = """a \\sim \\normal(10, 0.5);
b \\sim \\uniforme(-20,30);

x = a + b;

\\simulaciones(1000);
\\resultados(promedio,minimo,maximo);
"""

    response = client.post("/compilar", json={"modelo": modelo})
    assert response.status_code == 200

    data = response.json()
    assert data["valido"] is True
    assert data["codigo_python"] is not None
    assert data["ruta_archivo"] is not None
    assert "def simular_una_vez" in data["codigo_python"]


def test_api_simular_secuencial_hasta_resultado():
    jobs.clear()

    modelo = """a \\sim \\uniforme(0,1);
x = a;
\\simulaciones(1000);
\\resultados(promedio,minimo,maximo);
"""

    start_response = client.post(
        "/simular",
        json={
            "modelo": modelo,
            "modo": "secuencial",
            "n": 1000,
            "workers": 4,
            "chunk_size": 100,
            "semilla": 12345,
        },
    )
    assert start_response.status_code == 200

    start_data = start_response.json()
    assert "job_id" in start_data
    assert start_data["estado"] == "pendiente"

    job_id = start_data["job_id"]

    estado_final = esperar_job(job_id)
    assert estado_final["estado"] == "terminado"
    assert estado_final["avance"] == 100.0
    assert estado_final["corridas_completadas"] == 1000
    assert estado_final["corridas_totales"] == 1000

    result_response = client.get(f"/resultado/{job_id}")
    assert result_response.status_code == 200

    result_data = result_response.json()
    assert result_data["estado"] == "terminado"
    assert result_data["resultado"] is not None

    resultado = result_data["resultado"]
    assert resultado["corridas"] == 1000
    assert 0 <= resultado["minimo"] <= 1
    assert 0 <= resultado["maximo"] <= 1
    assert 0 <= resultado["promedio"] <= 1


def test_api_simular_concurrente_hasta_resultado():
    jobs.clear()

    modelo = """a \\sim \\uniforme(0,1);
x = a;
\\simulaciones(1000);
\\resultados(promedio,minimo,maximo);
"""

    start_response = client.post(
        "/simular",
        json={
            "modelo": modelo,
            "modo": "concurrente",
            "n": 1000,
            "workers": 4,
            "chunk_size": 250,
            "semilla": 12345,
        },
    )
    assert start_response.status_code == 200

    start_data = start_response.json()
    assert "job_id" in start_data

    job_id = start_data["job_id"]

    estado_final = esperar_job(job_id)
    assert estado_final["estado"] == "terminado"
    assert estado_final["avance"] == 100.0
    assert estado_final["corridas_completadas"] == 1000
    assert estado_final["corridas_totales"] == 1000

    result_response = client.get(f"/resultado/{job_id}")
    assert result_response.status_code == 200

    result_data = result_response.json()
    resultado = result_data["resultado"]

    assert resultado["tipo"] == "concurrente"
    assert resultado["corridas"] == 1000
    assert 0 <= resultado["minimo"] <= 1
    assert 0 <= resultado["maximo"] <= 1
    assert 0 <= resultado["promedio"] <= 1


def test_api_estado_job_inexistente():
    jobs.clear()

    response = client.get("/estado/job-que-no-existe")
    assert response.status_code == 200

    data = response.json()
    assert data["estado"] == "no_encontrado"


def test_api_resultado_job_inexistente():
    jobs.clear()

    response = client.get("/resultado/job-que-no-existe")
    assert response.status_code == 200

    data = response.json()
    assert data["estado"] == "no_encontrado"
    assert data["resultado"] is None