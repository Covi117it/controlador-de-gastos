import tkinter as tk

from ui.tokens import PALETA


class BarraProgreso(tk.Canvas):
    """Barra de progreso minimalista de 6px adaptable al ancho disponible."""

    def __init__(self, parent: tk.Misc, porcentaje: float, color: str) -> None:
        super().__init__(
            parent,
            height=6,
            bg=PALETA["campo"],
            highlightthickness=0,
            bd=0,
        )
        self._pct = max(0.0, min(100.0, porcentaje))
        self._color = color
        self.bind("<Configure>", self._dibujar)

    def _dibujar(self, _evento: object) -> None:
        self.delete("all")
        ancho = int(self.winfo_width() * (self._pct / 100.0))
        if ancho > 0:
            self.create_rectangle(0, 0, ancho, 6, fill=self._color, outline="")
