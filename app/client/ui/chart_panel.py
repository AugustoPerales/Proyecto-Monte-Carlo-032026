from tkinter import ttk

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure


class ChartPanel(ttk.LabelFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, text="Gráfica de resultados", padding=10, **kwargs)

        self.figure = Figure(figsize=(7, 4), dpi=100)
        self.ax = self.figure.add_subplot(111)
        self.ax.set_title("Serie de muestras")
        self.ax.set_xlabel("Índice")
        self.ax.set_ylabel("Valor")
        self.ax.grid(True)

        self.canvas = FigureCanvasTkAgg(self.figure, master=self)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

        self.mostrar_placeholder("Sin resultados todavía")

    def mostrar_placeholder(self, mensaje: str):
        self.ax.clear()
        self.ax.set_title("Gráfica de resultados")
        self.ax.text(
            0.5,
            0.5,
            mensaje,
            ha="center",
            va="center",
            transform=self.ax.transAxes,
        )
        self.ax.set_xticks([])
        self.ax.set_yticks([])
        self.canvas.draw()

    def limpiar(self):
        self.mostrar_placeholder("Sin resultados todavía")

    def actualizar_muestras(self, muestras):
        self.ax.clear()
        self.ax.set_title("Serie de muestras")
        self.ax.set_xlabel("Índice")
        self.ax.set_ylabel("Valor")
        self.ax.grid(True)

        if not muestras:
            self.ax.text(
                0.5,
                0.5,
                "No hay muestras disponibles",
                ha="center",
                va="center",
                transform=self.ax.transAxes,
            )
            self.ax.set_xticks([])
            self.ax.set_yticks([])
        else:
            x = list(range(1, len(muestras) + 1))
            self.ax.plot(x, muestras)

        self.canvas.draw()