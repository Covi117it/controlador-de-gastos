from datetime import date
import tkinter as tk
from tkinter import ttk

from services import reportes
from ui.componentes.franja_metricas import FranjaMetricas
from ui.componentes.tarjeta_desglose import TarjetaDesglose
from ui.tokens import ESPACIADO, PALETA, Fuentes
from ui.util_fecha import MESES_ES, desplazar_mes


class PanelResumen(tk.Frame):
    """Vista de resumen mensual que coordina selector de mes, KPIs y desgloses."""

    def __init__(self, parent: tk.Misc, fuentes: Fuentes) -> None:
        super().__init__(parent, bg=PALETA["papel"])
        self.fuentes = fuentes

        hoy = date.today()
        self.anio = hoy.year
        self.mes = hoy.month

        self._construir_interfaz()
        self.cargar_resumen()

    def _construir_interfaz(self) -> None:
        contenedor = tk.Frame(self, bg=PALETA["papel"])
        contenedor.pack(fill="both", expand=True, pady=(ESPACIADO["md"], 0))

        barra = tk.Frame(contenedor, bg=PALETA["papel"])
        barra.pack(fill="x", pady=(0, ESPACIADO["md"]))

        nav = tk.Frame(barra, bg=PALETA["papel"])
        nav.pack(side="left")

        ttk.Button(
            nav,
            text="‹",
            width=3,
            style="Secundario.TButton",
            command=lambda: self._mover(-1),
            cursor="hand2",
        ).pack(side="left")

        self.lbl_mes_titulo = tk.Label(
            nav,
            text="",
            width=18,
            bg=PALETA["papel"],
            fg=PALETA["tinta"],
            font=self.fuentes["titulo_seccion"],
        )
        self.lbl_mes_titulo.pack(side="left", padx=ESPACIADO["sm"])

        ttk.Button(
            nav,
            text="›",
            width=3,
            style="Secundario.TButton",
            command=lambda: self._mover(1),
            cursor="hand2",
        ).pack(side="left")

        self.franja = FranjaMetricas(contenedor, fuentes=self.fuentes)
        self.franja.pack(fill="x", pady=(0, ESPACIADO["md"]))

        cuerpo = tk.Frame(contenedor, bg=PALETA["papel"])
        cuerpo.pack(fill="both", expand=True)
        cuerpo.columnconfigure(0, weight=3, uniform="resumen")
        cuerpo.columnconfigure(1, weight=2, uniform="resumen")
        cuerpo.rowconfigure(0, weight=1)

        self.card_categorias = TarjetaDesglose(cuerpo, self.fuentes, "POR CATEGORÍA")
        self.card_categorias.grid(
            row=0, column=0, sticky="nsew", padx=(0, ESPACIADO["md"])
        )

        self.card_metodos = TarjetaDesglose(cuerpo, self.fuentes, "POR MÉTODO DE PAGO")
        self.card_metodos.grid(row=0, column=1, sticky="nsew")

    def cargar_resumen(self) -> None:
        """Consulta el resumen del mes activo y actualiza la pantalla."""
        self.lbl_mes_titulo.configure(text=f"{MESES_ES[self.mes]} {self.anio}")
        resumen = reportes.generar_resumen_mensual(f"{self.anio}-{self.mes:02d}")
        self.franja.actualizar(resumen)
        self.card_categorias.actualizar(resumen["por_categoria"], "categoria")
        self.card_metodos.actualizar(resumen["por_metodo"], "metodo")

    def _mover(self, delta: int) -> None:
        self.anio, self.mes = desplazar_mes(self.anio, self.mes, delta)
        self.cargar_resumen()
