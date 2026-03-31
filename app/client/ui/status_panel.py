import tkinter as tk
from tkinter import ttk
from tkinter.scrolledtext import ScrolledText


class StatusPanel(ttk.LabelFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, text="Estado y mensajes", padding=10, **kwargs)

        self.columnconfigure(0, weight=1)
        self.rowconfigure(5, weight=1)

        self.estado_var = tk.StringVar(value="Listo")
        self.detalle_var = tk.StringVar(value="Sin actividad")
        self.progreso_var = tk.StringVar(value="Progreso: 0 %")

        ttk.Label(self, text="Estado actual:").grid(row=0, column=0, sticky="w")
        ttk.Label(self, textvariable=self.estado_var).grid(
            row=1, column=0, sticky="w", pady=(0, 4)
        )

        ttk.Label(self, textvariable=self.detalle_var, wraplength=320).grid(
            row=2, column=0, sticky="ew", pady=(0, 4)
        )

        ttk.Label(self, textvariable=self.progreso_var).grid(
            row=3, column=0, sticky="w", pady=(0, 4)
        )

        self.progress = ttk.Progressbar(self, mode="determinate", maximum=100)
        self.progress.grid(row=4, column=0, sticky="ew", pady=(0, 8))

        self.messages = ScrolledText(self, wrap=tk.WORD, height=14, font=("Consolas", 10))
        self.messages.grid(row=5, column=0, sticky="nsew")

    def set_estado(self, estado: str, detalle: str = ""):
        self.estado_var.set(estado)
        self.detalle_var.set(detalle if detalle else " ")

    def reset_progreso(self):
        self.progress["value"] = 0
        self.progreso_var.set("Progreso: 0 %")

    def set_progreso(self, porcentaje: float):
        try:
            porcentaje = float(porcentaje)
        except Exception:
            porcentaje = 0.0

        porcentaje = max(0.0, min(100.0, porcentaje))
        self.progress["value"] = porcentaje
        self.progreso_var.set(f"Progreso: {porcentaje:.2f} %")

    def iniciar_espera(self):
        self.reset_progreso()

    def detener_espera(self):
        pass

    def limpiar_mensajes(self):
        self.messages.delete("1.0", tk.END)

    def agregar_mensaje(self, mensaje: str):
        self.messages.insert(tk.END, mensaje + "\n")
        self.messages.see(tk.END)

    def mostrar_errores(self, errores):
        if not errores:
            return
        for error in errores:
            self.agregar_mensaje(f"[ERROR] {error}")