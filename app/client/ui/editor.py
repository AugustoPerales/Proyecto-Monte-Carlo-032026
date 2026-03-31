import tkinter as tk
from tkinter import ttk
from tkinter.scrolledtext import ScrolledText


MODELO_EJEMPLO = """a \\sim \\normal(10, 0.5);
b \\sim \\tabla((10,0.5),(15,0.3),(20,0.2));
c \\sim \\uniforme(-20,30);

x = a + b - c;

\\simulaciones(1000000);
\\resultados(promedio,minimo,maximo);
"""


class EditorPanel(ttk.LabelFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, text="Editor del modelo DSL", padding=10, **kwargs)

        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)

        toolbar = ttk.Frame(self)
        toolbar.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        toolbar.columnconfigure(0, weight=1)

        ttk.Button(toolbar, text="Cargar ejemplo", command=self.cargar_ejemplo).grid(
            row=0, column=0, sticky="w", padx=(0, 8)
        )
        ttk.Button(toolbar, text="Limpiar", command=self.limpiar).grid(
            row=0, column=1, sticky="w"
        )

        self.text = ScrolledText(self, wrap=tk.WORD, height=20, font=("Consolas", 11))
        self.text.grid(row=1, column=0, sticky="nsew")

        self.cargar_ejemplo()

    def get_modelo(self) -> str:
        return self.text.get("1.0", tk.END).strip()

    def set_modelo(self, texto: str):
        self.text.delete("1.0", tk.END)
        self.text.insert("1.0", texto)

    def cargar_ejemplo(self):
        self.set_modelo(MODELO_EJEMPLO)

    def limpiar(self):
        self.set_modelo("")