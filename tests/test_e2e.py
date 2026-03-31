import time

from fastapi.testclient import TestClient

from app.api.main import app
from app.api.services import jobs

client = TestClient(app)


def esperar_job(job_id: str, timeout=20):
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


def test_flujo_completo_secuencial():
    jobs.clear()

    modelo = """a \\sim \\normal(10, 0.5);
b \\sim \\uniforme(-20,30);
c \\sim \\tabla((10,0.5),(20,0.5));

x = a + b - c;

\\simulaciones(1000);
\\resultados(promedio,minimo,maximo);
"""

    # 1) Validar
    response_validar = client.post("/validar", json={"modelo": modelo})
    assert response_validar.status_code == 200
    data_validar = response_validar.json()
    assert data_validar["valido"] is True

    # 2) Compilar
    response_compilar = client.post("/compilar", json={"modelo": modelo})
    assert response_compilar.status_code == 200
    data_compilar = response_compilar.json()
    assert data_compilar["valido"] is True
    assert data_compilar["codigo_python"] is not None
    assert "def simular_una_vez" in data_compilar["codigo_python"]

    # 3) Simular
    response_simular = client.post(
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
    assert response_simular.status_code == 200

    data_simular = response_simular.json()
    assert "job_id" in data_simular
    job_id = data_simular["job_id"]

    # 4) Esperar estado final
    estado_final = esperar_job(job_id)
    assert estado_final["estado"] == "terminado"
    assert estado_final["avance"] == 100.0
    assert estado_final["corridas_completadas"] == 1000
    assert estado_final["corridas_totales"] == 1000

    # 5) Obtener resultado
    response_resultado = client.get(f"/resultado/{job_id}")
    assert response_resultado.status_code == 200

    data_resultado = response_resultado.json()
    assert data_resultado["estado"] == "terminado"
    assert data_resultado["resultado"] is not None

    resultado = data_resultado["resultado"]
    assert resultado["tipo"] == "secuencial"
    assert resultado["corridas"] == 1000
    assert isinstance(resultado["promedio"], float)
    assert isinstance(resultado["minimo"], float)
    assert isinstance(resultado["maximo"], float)
    assert resultado["minimo"] <= resultado["maximo"]


def test_flujo_completo_concurrente():
    jobs.clear()

    modelo = """a \\sim \\uniforme(0,1);
x = a;
\\simulaciones(2000);
\\resultados(promedio,minimo,maximo);
"""

    # 1) Validar
    response_validar = client.post("/validar", json={"modelo": modelo})
    assert response_validar.status_code == 200
    assert response_validar.json()["valido"] is True

    # 2) Compilar
    response_compilar = client.post("/compilar", json={"modelo": modelo})
    assert response_compilar.status_code == 200
    assert response_compilar.json()["valido"] is True

    # 3) Simular concurrente
    response_simular = client.post(
        "/simular",
        json={
            "modelo": modelo,
            "modo": "concurrente",
            "n": 2000,
            "workers": 4,
            "chunk_size": 500,
            "semilla": 12345,
        },
    )
    assert response_simular.status_code == 200

    job_id = response_simular.json()["job_id"]

    # 4) Esperar
    estado_final = esperar_job(job_id)
    assert estado_final["estado"] == "terminado"
    assert estado_final["avance"] == 100.0
    assert estado_final["corridas_completadas"] == 2000

    # 5) Resultado final
    response_resultado = client.get(f"/resultado/{job_id}")
    assert response_resultado.status_code == 200

    resultado = response_resultado.json()["resultado"]
    assert resultado["tipo"] == "concurrente"
    assert resultado["corridas"] == 2000
    assert 0 <= resultado["minimo"] <= 1
    assert 0 <= resultado["maximo"] <= 1
    assert 0 <= resultado["promedio"] <= 1


def test_flujo_completo_falla_con_modelo_invalido():
    jobs.clear()

    modelo = """a \\sim \\normal(10, -2);
x = a;
\\simulaciones(1000);
\\resultados(promedio);
"""

    # Validación debe fallar
    response_validar = client.post("/validar", json={"modelo": modelo})
    assert response_validar.status_code == 200
    data_validar = response_validar.json()
    assert data_validar["valido"] is False
    assert len(data_validar["errores"]) > 0

    # Compilación también debe fallar
    response_compilar = client.post("/compilar", json={"modelo": modelo})
    assert response_compilar.status_code == 200
    data_compilar = response_compilar.json()
    assert data_compilar["valido"] is False
    assert len(data_compilar["errores"]) > 0