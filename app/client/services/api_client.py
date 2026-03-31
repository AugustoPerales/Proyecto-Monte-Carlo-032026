import requests


class APIClient:
    def __init__(self, base_url: str = "http://127.0.0.1:8000"):
        self.base_url = base_url.rstrip("/")

    def set_base_url(self, base_url: str):
        self.base_url = base_url.rstrip("/")

    def _post(self, path: str, payload: dict, timeout: int = 60):
        url = f"{self.base_url}{path}"
        try:
            response = requests.post(url, json=payload, timeout=timeout)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            raise RuntimeError(f"Error de comunicación con el backend: {e}")

    def _get(self, path: str, timeout: int = 60):
        url = f"{self.base_url}{path}"
        try:
            response = requests.get(url, timeout=timeout)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            raise RuntimeError(f"Error de comunicación con el backend: {e}")

    def validar_modelo(self, modelo: str):
        return self._post("/validar", {"modelo": modelo})

    def compilar_modelo(self, modelo: str):
        return self._post("/compilar", {"modelo": modelo})

    def iniciar_simulacion(
        self,
        modelo: str,
        modo: str,
        n: int,
        workers: int,
        chunk_size: int,
        semilla: int,
    ):
        payload = {
            "modelo": modelo,
            "modo": modo,
            "n": n,
            "workers": workers,
            "chunk_size": chunk_size,
            "semilla": semilla,
        }
        return self._post("/simular", payload)

    def consultar_estado(self, job_id: str):
        return self._get(f"/estado/{job_id}")

    def consultar_resultado(self, job_id: str):
        return self._get(f"/resultado/{job_id}")