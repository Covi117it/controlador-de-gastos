import tkinter as tk
from typing import Any

from config import MONEDA
from ui.tokens import ESPACIADO, PALETA, Fuentes


class FranjaMetricas(tk.Frame):
    """Franja editorial de 3 KPIs mensuales con separadores verticales de 1px."""

    def __init__(self, parent: tk.Misc, fuentes: Fuentes) -> None:
        super().__init__(
            parent,
            bg=PALETA["folio"],
            highlightbackground=PALETA["borde_suave"],
            highlightthickness=1,
            padx=ESPACIADO["lg"],
            pady=ESPACIADO["md"],
        )
        self.fuentes = fuentes
        self._construir()

    def _separador(self) -> None:
        tk.Frame(self, bg=PALETA["borde_suave"], width=1).pack(
            side="left", fill="y", padx=ESPACIADO["lg"]
        )

    def _construir(self) -> None:
        col_total = tk.Frame(self, bg=PALETA["folio"])
        col_total.pack(side="left", fill="x", expand=True)
        tk.Label(
            col_total,
            text="TOTAL GASTADO EN EL MES",
            bg=PALETA["folio"],
            fg=PALETA["tinta_tenue"],
            font=self.fuentes["etiqueta_meta"],
        ).pack(anchor="w")
        self.lbl_total = tk.Label(
            col_total,
            text=f"{MONEDA}0.00",
            bg=PALETA["folio"],
            fg=PALETA["tinta"],
            font=self.fuentes["cifra_hero"],
        )
        self.lbl_total.pack(anchor="w", pady=(2, 0))

        self._separador()

        col_comp = tk.Frame(self, bg=PALETA["folio"])
        col_comp.pack(side="left", fill="x", expand=True)
        self.lbl_comp_titulo = tk.Label(
            col_comp,
            text="VS. MES ANTERIOR",
            bg=PALETA["folio"],
            fg=PALETA["tinta_tenue"],
            font=self.fuentes["etiqueta_meta"],
        )
        self.lbl_comp_titulo.pack(anchor="w")
        self.lbl_comp_valor = tk.Label(
            col_comp,
            text="Sin datos previos",
            bg=PALETA["folio"],
            fg=PALETA["tinta_tenue"],
            font=self.fuentes["titulo_seccion"],
        )
        self.lbl_comp_valor.pack(anchor="w", pady=(4, 0))
        self.lbl_comp_detalle = tk.Label(
            col_comp,
            text="",
            bg=PALETA["folio"],
            fg=PALETA["tinta_tenue"],
            font=self.fuentes["etiqueta"],
        )
        self.lbl_comp_detalle.pack(anchor="w")

        self._separador()

        col_mov = tk.Frame(self, bg=PALETA["folio"])
        col_mov.pack(side="left", fill="x", expand=True)
        tk.Label(
            col_mov,
            text="MOVIMIENTOS · PROMEDIO",
            bg=PALETA["folio"],
            fg=PALETA["tinta_tenue"],
            font=self.fuentes["etiqueta_meta"],
        ).pack(anchor="w")
        self.lbl_cantidad = tk.Label(
            col_mov,
            text="0 movimientos",
            bg=PALETA["folio"],
            fg=PALETA["tinta"],
            font=self.fuentes["titulo_seccion"],
        )
        self.lbl_cantidad.pack(anchor="w", pady=(4, 0))
        self.lbl_promedio = tk.Label(
            col_mov,
            text=f"Promedio: {MONEDA}0.00",
            bg=PALETA["folio"],
            fg=PALETA["tinta_tenue"],
            font=self.fuentes["etiqueta"],
        )
        self.lbl_promedio.pack(anchor="w")

    def actualizar(self, resumen: dict[str, Any]) -> None:
        self.lbl_total.configure(text=f"{MONEDA}{resumen['total_gastado']:,.2f}")
        self.lbl_comp_titulo.configure(text=f"VS. {resumen['mes_anterior']}")

        if resumen["total_anterior"] == 0 and resumen["total_gastado"] == 0:
            self.lbl_comp_valor.configure(text="Sin movimientos", fg=PALETA["tinta_tenue"])
            self.lbl_comp_detalle.configure(text="")
        elif resumen["total_anterior"] == 0:
            self.lbl_comp_valor.configure(text="Sin datos previos", fg=PALETA["tinta_sec"])
            self.lbl_comp_detalle.configure(text=f"{resumen['mes_anterior']}: {MONEDA}0.00")
        else:
            diff = float(resumen["diferencia"])
            pct = float(resumen["variacion_pct"])
            signo = "+" if diff > 0 else ""
            color = PALETA["peligro"] if diff > 0 else PALETA["acento"]
            self.lbl_comp_valor.configure(text=f"{signo}{MONEDA}{diff:,.2f}", fg=color)
            self.lbl_comp_detalle.configure(
                text=f"{signo}{pct:.1f}% (antes {MONEDA}{resumen['total_anterior']:,.2f})"
            )

        cantidad = int(resumen["cantidad_movimientos"])
        palabra = "movimiento" if cantidad == 1 else "movimientos"
        self.lbl_cantidad.configure(text=f"{cantidad} {palabra}")
        self.lbl_promedio.configure(text=f"Promedio: {MONEDA}{resumen['promedio']:,.2f}")
