import tkinter as tk
from typing import Any

from config import MONEDA
from ui.componentes.barra_progreso import BarraProgreso
from ui.tokens import ESPACIADO, PALETA, Fuentes


class TarjetaDesglose(tk.Frame):
    """Tarjeta que muestra una lista de elementos con barras de proporción."""

    def __init__(self, parent: tk.Misc, fuentes: Fuentes, titulo: str) -> None:
        super().__init__(
            parent,
            bg=PALETA["folio"],
            highlightbackground=PALETA["borde_suave"],
            highlightthickness=1,
            padx=ESPACIADO["lg"],
            pady=ESPACIADO["md"],
        )
        self.fuentes = fuentes
        self.titulo = titulo

    def actualizar(self, items: list[dict[str, Any]], clave_nombre: str) -> None:
        for widget in self.winfo_children():
            widget.destroy()

        tk.Label(
            self,
            text=self.titulo,
            bg=PALETA["folio"],
            fg=PALETA["tinta_tenue"],
            font=self.fuentes["etiqueta_meta"],
        ).pack(anchor="w", pady=(0, ESPACIADO["md"]))

        for item in items:
            gastado = float(item["gastado"])
            porcentaje = float(item["porcentaje"])
            cantidad = int(item["cantidad"])
            tiene_gasto = gastado > 0
            excedido = bool(item.get("excedido", False))

            fila = tk.Frame(self, bg=PALETA["folio"])
            fila.pack(fill="x", pady=(0, ESPACIADO["md"]))

            encabezado = tk.Frame(fila, bg=PALETA["folio"])
            encabezado.pack(fill="x", pady=(0, 4))

            color_nombre = PALETA["tinta"] if tiene_gasto else PALETA["tinta_tenue"]
            fuente_nombre = "cuerpo_bold" if tiene_gasto else "cuerpo"

            tk.Label(
                encabezado,
                text=str(item[clave_nombre]),
                bg=PALETA["folio"],
                fg=color_nombre,
                font=self.fuentes[fuente_nombre],
            ).pack(side="left")

            if tiene_gasto:
                tk.Label(
                    encabezado,
                    text=f"  ·  {cantidad}",
                    bg=PALETA["folio"],
                    fg=PALETA["tinta_tenue"],
                    font=self.fuentes["etiqueta"],
                ).pack(side="left")

            tk.Label(
                encabezado,
                text=f"{MONEDA}{gastado:,.2f}",
                bg=PALETA["folio"],
                fg=color_nombre,
                font=self.fuentes["cifra_tabla"],
            ).pack(side="right")

            tk.Label(
                encabezado,
                text=f"{porcentaje:.1f}%   ",
                bg=PALETA["folio"],
                fg=PALETA["tinta_tenue"],
                font=self.fuentes["etiqueta"],
            ).pack(side="right")

            color_barra = PALETA["peligro"] if excedido else PALETA["acento"]
            BarraProgreso(fila, porcentaje, color_barra).pack(fill="x")
