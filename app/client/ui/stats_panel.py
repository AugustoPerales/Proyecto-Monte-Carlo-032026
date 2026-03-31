import tkinter as tk
from tkinter import ttk


class StatsPanel(ttk.LabelFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, text="Resumen estadístico", padding=10, **kwargs)

        self.columnconfigure(1, weight=1)

        self.promedio_var = tk.StringVar(value="-")
        self.minimo_var = tk.StringVar(value="-")
        self.maximo_var = tk.StringVar(value="-")
        self.Iteraciones_var = tk.StringVar(value="-")

        ttk.Label(self, text="Promedio:").grid(row=0, column=0, sticky="w", padx=(0, 8), pady=2)
        ttk.Label(self, textvariable=self.promedio_var).grid(row=0, column=1, sticky="w", pady=2)

        ttk.Label(self, text="Mínimo:").grid(row=1, column=0, sticky="w", padx=(0, 8), pady=2)
        ttk.Label(self, textvariable=self.minimo_var).grid(row=1, column=1, sticky="w", pady=2)

        ttk.Label(self, text="Máximo:").grid(row=2, column=0, sticky="w", padx=(0, 8), pady=2)
        ttk.Label(self, textvariable=self.maximo_var).grid(row=2, column=1, sticky="w", pady=2)

        ttk.Label(self, text="Iteraciones:").grid(row=3, column=0, sticky="w", padx=(0, 8), pady=2)
        ttk.Label(self, textvariable=self.Iteraciones_var).grid(row=3, column=1, sticky="w", pady=2)

    def reset(self):
        self.promedio_var.set("-")
        self.minimo_var.set("-")
        self.maximo_var.set("-")
        self.Iteraciones_var.set("-")

    def actualizar(self, resultado: dict):
        self.promedio_var.set(str(resultado.get("promedio", "-")))
        self.minimo_var.set(str(resultado.get("minimo", "-")))
        self.maximo_var.set(str(resultado.get("maximo", "-")))
        self.Iteraciones_var.set(str(resultado.get("Iteraciones", "-")))