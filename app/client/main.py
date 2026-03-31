import tkinter as tk
from tkinter import ttk, messagebox
from tkinter.scrolledtext import ScrolledText

from app.client.services.api_client import APIClient
from app.client.ui.chart_panel import ChartPanel
from app.client.ui.editor import EditorPanel
from app.client.ui.stats_panel import StatsPanel
from app.client.ui.status_panel import StatusPanel


class MonteCarloClientApp(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title("Cliente Monte Carlo - EXOAL")
        self.geometry("1400x900")
        self.minsize(1200, 760)

        self.api = APIClient()
        self.job_id = None
        self.modelo_validado = False
        self.modelo_compilado = False
        self.last_logged_estado = None
        self.last_progress_bucket = -1

        self.base_url_var = tk.StringVar(value="http://127.0.0.1:8000")
        self.modo_var = tk.StringVar(value="secuencial")
        self.n_var = tk.StringVar(value="1000")
        self.workers_var = tk.StringVar(value="4")
        self.chunk_size_var = tk.StringVar(value="250")
        self.semilla_var = tk.StringVar(value="12345")

        self._crear_ui()
        self._actualizar_estado_botones()

    def _crear_ui(self):
        self.columnconfigure(0, weight=1)
        self.rowconfigure(2, weight=1)
        self.rowconfigure(3, weight=1)

        self._crear_toolbar()
        self._crear_panel_superior()
        self._crear_panel_inferior()

    def _crear_toolbar(self):
        frame = ttk.LabelFrame(self, text="Configuración de conexión y simulación", padding=10)
        frame.grid(row=0, column=0, sticky="ew", padx=10, pady=10)

        for i in range(12):
            frame.columnconfigure(i, weight=0)
        frame.columnconfigure(11, weight=1)

        ttk.Label(frame, text="Backend URL:").grid(row=0, column=0, sticky="w")
        ttk.Entry(frame, textvariable=self.base_url_var, width=28).grid(
            row=0, column=1, sticky="w", padx=(4, 10)
        )

        ttk.Label(frame, text="Modo:").grid(row=0, column=2, sticky="w")
        ttk.Combobox(
            frame,
            textvariable=self.modo_var,
            values=["secuencial", "concurrente"],
            state="readonly",
            width=14,
        ).grid(row=0, column=3, sticky="w", padx=(4, 10))

        ttk.Label(frame, text="n:").grid(row=0, column=4, sticky="w")
        ttk.Entry(frame, textvariable=self.n_var, width=10).grid(
            row=0, column=5, sticky="w", padx=(4, 10)
        )

        ttk.Label(frame, text="Workers:").grid(row=0, column=6, sticky="w")
        ttk.Entry(frame, textvariable=self.workers_var, width=10).grid(
            row=0, column=7, sticky="w", padx=(4, 10)
        )

        ttk.Label(frame, text="Chunk size:").grid(row=0, column=8, sticky="w")
        ttk.Entry(frame, textvariable=self.chunk_size_var, width=10).grid(
            row=0, column=9, sticky="w", padx=(4, 10)
        )

        ttk.Label(frame, text="Semilla:").grid(row=0, column=10, sticky="w")
        ttk.Entry(frame, textvariable=self.semilla_var, width=10).grid(
            row=0, column=11, sticky="w", padx=(4, 10)
        )

        botones = ttk.Frame(frame)
        botones.grid(row=1, column=0, columnspan=12, sticky="ew", pady=(10, 0))

        self.btn_validar = ttk.Button(botones, text="Validar", command=self.on_validar)
        self.btn_validar.grid(row=0, column=0, padx=(0, 8))

        self.btn_compilar = ttk.Button(botones, text="Compilar", command=self.on_compilar)
        self.btn_compilar.grid(row=0, column=1, padx=(0, 8))

        self.btn_simular = ttk.Button(botones, text="Simular", command=self.on_simular)
        self.btn_simular.grid(row=0, column=2)

    def _crear_panel_superior(self):
        superior = ttk.Frame(self)
        superior.grid(row=2, column=0, sticky="nsew", padx=10, pady=(0, 10))
        superior.columnconfigure(0, weight=3)
        superior.columnconfigure(1, weight=2)
        superior.rowconfigure(0, weight=1)

        notebook = ttk.Notebook(superior)
        notebook.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        tab_modelo = ttk.Frame(notebook)
        tab_modelo.rowconfigure(0, weight=1)
        tab_modelo.columnconfigure(0, weight=1)

        tab_codigo = ttk.Frame(notebook)
        tab_codigo.rowconfigure(0, weight=1)
        tab_codigo.columnconfigure(0, weight=1)

        notebook.add(tab_modelo, text="Modelo DSL")
        notebook.add(tab_codigo, text="Código Python generado")

        self.editor_panel = EditorPanel(tab_modelo)
        self.editor_panel.grid(row=0, column=0, sticky="nsew")

        self.code_text = ScrolledText(tab_codigo, wrap=tk.WORD, font=("Consolas", 10))
        self.code_text.grid(row=0, column=0, sticky="nsew")
        self._set_codigo_python("")

        lateral = ttk.Frame(superior)
        lateral.grid(row=0, column=1, sticky="nsew")
        lateral.columnconfigure(0, weight=1)
        lateral.rowconfigure(0, weight=2)
        lateral.rowconfigure(1, weight=1)

        self.status_panel = StatusPanel(lateral)
        self.status_panel.grid(row=0, column=0, sticky="nsew", pady=(0, 10))

        self.stats_panel = StatsPanel(lateral)
        self.stats_panel.grid(row=1, column=0, sticky="ew")

    def _crear_panel_inferior(self):
        inferior = ttk.Frame(self)
        inferior.grid(row=3, column=0, sticky="nsew", padx=10, pady=(0, 10))
        inferior.columnconfigure(0, weight=1)
        inferior.rowconfigure(0, weight=1)

        self.chart_panel = ChartPanel(inferior)
        self.chart_panel.grid(row=0, column=0, sticky="nsew")

    def _get_api(self):
        self.api.set_base_url(self.base_url_var.get().strip())
        return self.api

    def _get_payload_simulacion(self):
        try:
            payload = {
                "modo": self.modo_var.get().strip(),
                "n": int(self.n_var.get().strip()),
                "workers": int(self.workers_var.get().strip()),
                "chunk_size": int(self.chunk_size_var.get().strip()),
                "semilla": int(self.semilla_var.get().strip()),
            }
            return payload
        except ValueError:
            raise ValueError(
                "Los parámetros n, workers, chunk size y semilla deben ser numéricos."
            )

    def _set_codigo_python(self, codigo: str):
        self.code_text.config(state="normal")
        self.code_text.delete("1.0", tk.END)
        self.code_text.insert("1.0", codigo)
        self.code_text.config(state="disabled")

    def _actualizar_estado_botones(self, ejecutando: bool = False):
        if ejecutando:
            self.btn_validar.config(state="disabled")
            self.btn_compilar.config(state="disabled")
            self.btn_simular.config(state="disabled")
            return

        self.btn_validar.config(state="normal")
        self.btn_compilar.config(
            state="normal" if self.modelo_validado else "disabled"
        )
        self.btn_simular.config(
            state="normal" if self.modelo_compilado else "disabled"
        )

    def on_validar(self):
        modelo = self.editor_panel.get_modelo()
        if not modelo:
            messagebox.showwarning(
                "Atención", "Debes capturar un modelo antes de validar."
            )
            return

        self._get_api()
        self.status_panel.limpiar_mensajes()
        self.status_panel.set_estado("Validando", "Enviando modelo al backend...")
        self.status_panel.reset_progreso()
        self.status_panel.agregar_mensaje("[INFO] Iniciando validación...")
        self.stats_panel.reset()
        self.chart_panel.limpiar()
        self._set_codigo_python("")

        try:
            respuesta = self.api.validar_modelo(modelo)
        except Exception as e:
            self.modelo_validado = False
            self.modelo_compilado = False
            self._actualizar_estado_botones()
            self.status_panel.set_estado("Error", str(e))
            self.status_panel.agregar_mensaje(f"[ERROR] {e}")
            return

        if respuesta.get("valido"):
            self.modelo_validado = True
            self.modelo_compilado = False
            self.status_panel.set_estado(
                "Validación exitosa",
                "El modelo superó las capas de validación.",
            )
            self.status_panel.agregar_mensaje("[OK] El modelo es válido.")
        else:
            self.modelo_validado = False
            self.modelo_compilado = False
            self.status_panel.set_estado(
                "Validación fallida",
                "Corrige los errores antes de continuar.",
            )
            self.status_panel.mostrar_errores(respuesta.get("errores", []))

        self._actualizar_estado_botones()

    def on_compilar(self):
        modelo = self.editor_panel.get_modelo()
        if not modelo:
            messagebox.showwarning(
                "Atención", "Debes capturar un modelo antes de compilar."
            )
            return

        self._get_api()
        self.status_panel.set_estado(
            "Compilando", "Traduciendo AST a Python controlado..."
        )
        self.status_panel.agregar_mensaje("[INFO] Iniciando compilación...")

        try:
            respuesta = self.api.compilar_modelo(modelo)
        except Exception as e:
            self.modelo_compilado = False
            self._actualizar_estado_botones()
            self.status_panel.set_estado("Error", str(e))
            self.status_panel.agregar_mensaje(f"[ERROR] {e}")
            return

        if respuesta.get("valido"):
            self.modelo_compilado = True
            self._set_codigo_python(respuesta.get("codigo_python", ""))
            self.status_panel.set_estado(
                "Compilación exitosa", "Se generó el script Python."
            )
            ruta = respuesta.get("ruta_archivo", "")
            self.status_panel.agregar_mensaje(f"[OK] Script generado en: {ruta}")
        else:
            self.modelo_compilado = False
            self.status_panel.set_estado(
                "Compilación fallida",
                "No fue posible generar el script Python.",
            )
            self.status_panel.mostrar_errores(respuesta.get("errores", []))

        self._actualizar_estado_botones()

    def on_simular(self):
        modelo = self.editor_panel.get_modelo()
        if not modelo:
            messagebox.showwarning(
                "Atención", "Debes capturar un modelo antes de simular."
            )
            return

        try:
            config = self._get_payload_simulacion()
        except ValueError as e:
            messagebox.showerror("Error en parámetros", str(e))
            return

        self._get_api()
        self.last_logged_estado = None
        self.last_progress_bucket = -1

        self.status_panel.set_estado(
            "Enviando solicitud",
            "Creando job de simulación...",
        )
        self.status_panel.agregar_mensaje(
            f"[INFO] Solicitando simulación en modo {config['modo']} con n={config['n']}."
        )
        self.status_panel.iniciar_espera()
        self.stats_panel.reset()
        self.chart_panel.mostrar_placeholder("Esperando progreso del backend...")
        self._actualizar_estado_botones(ejecutando=True)

        try:
            respuesta = self.api.iniciar_simulacion(
                modelo=modelo,
                modo=config["modo"],
                n=config["n"],
                workers=config["workers"],
                chunk_size=config["chunk_size"],
                semilla=config["semilla"],
            )
        except Exception as e:
            self.status_panel.detener_espera()
            self._actualizar_estado_botones()
            self.status_panel.set_estado("Error", str(e))
            self.status_panel.agregar_mensaje(f"[ERROR] {e}")
            return

        self.job_id = respuesta.get("job_id")
        self.status_panel.set_estado("Pendiente", f"Job creado: {self.job_id}")
        self.status_panel.agregar_mensaje(f"[INFO] Job ID: {self.job_id}")
        self.after(700, self._poll_estado_job)

    def _poll_estado_job(self):
        if not self.job_id:
            return

        try:
            estado = self.api.consultar_estado(self.job_id)
        except Exception as e:
            self.status_panel.detener_espera()
            self._actualizar_estado_botones()
            self.status_panel.set_estado("Error", str(e))
            self.status_panel.agregar_mensaje(f"[ERROR] {e}")
            return

        estado_actual = estado.get("estado", "desconocido")
        detalle = estado.get("detalle") or ""
        avance = estado.get("avance")
        iteraciones_completadas = estado.get("iteraciones_completadas")
        iteraciones_totales = estado.get("iteraciones_totales")
        muestras_parciales = estado.get("muestras_parciales") or []
        estadisticas_parciales = estado.get("estadisticas_parciales") or {}

        progreso_detalle = detalle
        if iteraciones_completadas is not None and iteraciones_totales is not None:
            progreso_texto = f"iteraciones completadas: {iteraciones_completadas}/{iteraciones_totales}"
            progreso_detalle = (
                f"{detalle} | {progreso_texto}" if detalle else progreso_texto
            )

        self.status_panel.set_estado(estado_actual.capitalize(), progreso_detalle)

        if avance is not None:
            self.status_panel.set_progreso(avance)

            bucket = int(float(avance) // 10)
            if bucket != self.last_progress_bucket:
                self.last_progress_bucket = bucket
                self.status_panel.agregar_mensaje(
                    f"[INFO] Avance: {float(avance):.2f}%"
                )

        if estadisticas_parciales and estadisticas_parciales.get("iteraciones"):
            self.stats_panel.actualizar(estadisticas_parciales)

        if muestras_parciales:
            self.chart_panel.actualizar_muestras(muestras_parciales)

        if estado_actual != self.last_logged_estado:
            self.last_logged_estado = estado_actual
            self.status_panel.agregar_mensaje(
                f"[INFO] Estado del job: {estado_actual}"
            )

        if estado_actual in ("pendiente", "compilando", "simulando"):
            self.after(700, self._poll_estado_job)
            return

        if estado_actual == "terminado":
            self._obtener_resultado_final()
            return

        if estado_actual in ("error", "no_encontrado"):
            self.status_panel.detener_espera()
            self._actualizar_estado_botones()
            self.status_panel.agregar_mensaje(
                f"[ERROR] Estado final: {estado_actual} - {detalle}"
            )
            return

        self.status_panel.detener_espera()
        self._actualizar_estado_botones()

    def _obtener_resultado_final(self):
        try:
            respuesta = self.api.consultar_resultado(self.job_id)
        except Exception as e:
            self.status_panel.detener_espera()
            self._actualizar_estado_botones()
            self.status_panel.set_estado("Error", str(e))
            self.status_panel.agregar_mensaje(f"[ERROR] {e}")
            return

        self.status_panel.detener_espera()
        self._actualizar_estado_botones()

        if respuesta.get("estado") != "terminado":
            error = (
                respuesta.get("error")
                or "No fue posible recuperar un resultado terminado."
            )
            self.status_panel.set_estado("Error", error)
            self.status_panel.agregar_mensaje(f"[ERROR] {error}")
            return

        resultado = respuesta.get("resultado") or {}
        self.stats_panel.actualizar(resultado)
        self.chart_panel.actualizar_muestras(resultado.get("muestras", []))
        self.status_panel.set_progreso(100.0)
        self.status_panel.set_estado(
            "Terminado", "Simulación finalizada correctamente."
        )
        self.status_panel.agregar_mensaje("[OK] Resultado final recibido del backend.")
        self.status_panel.agregar_mensaje(
            f"[OK] Iteraciones: {resultado.get('corridas', '-')}, "
            f"Promedio: {resultado.get('promedio', '-')}, "
            f"Mínimo: {resultado.get('minimo', '-')}, "
            f"Máximo: {resultado.get('maximo', '-')}"
        )

    def mainloop(self, n=0):
        super().mainloop(n)


def main():
    app = MonteCarloClientApp()
    app.mainloop()


if __name__ == "__main__":
    main()