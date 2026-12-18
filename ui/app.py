from datetime import date
import tkinter as tk
from tkinter import ttk

from ui.formulario_gasto import FormularioGasto
from ui.lista_gastos import ListaGastos
from ui.panel_resumen import PanelResumen
from ui.panel_banco import PanelBanco
from ui.tema import ESPACIADO, PALETA, aplicar_tema


class App(tk.Tk):
    """Ventana principal de la aplicación Kenta."""

    def __init__(self) -> None:
        super().__init__()
        self.title("Kenta — Control de gastos")
        self.geometry("980x700")
        self.minsize(860, 580)

        self.fuentes = aplicar_tema(self)

        self._construir_interfaz()

        # Coloca el foco directo en el monto al abrir la app
        self.formulario.entry_monto.focus_set()

    def _construir_interfaz(self) -> None:
        contenedor = tk.Frame(
            self,
            bg=PALETA["papel"],
            padx=ESPACIADO["lg"],
            pady=ESPACIADO["lg"],
        )
        contenedor.pack(fill="both", expand=True)

        # Cabecera editorial sobre el lienzo base
        cabecera = tk.Frame(contenedor, bg=PALETA["papel"])
        cabecera.pack(fill="x", pady=(0, ESPACIADO["md"]))

        bloque_titulo = tk.Frame(cabecera, bg=PALETA["papel"])
        bloque_titulo.pack(side="left")

        tk.Label(
            bloque_titulo,
            text="Kenta",
            bg=PALETA["papel"],
            fg=PALETA["tinta"],
            font=self.fuentes["titulo_seccion"],
        ).pack(anchor="w")

        tk.Label(
            bloque_titulo,
            text="Registro personal de gastos y movimientos",
            bg=PALETA["papel"],
            fg=PALETA["tinta_sec"],
            font=self.fuentes["etiqueta"],
        ).pack(anchor="w")

        fecha_hoy = date.today().strftime("%d / %m / %Y")
        tk.Label(
            cabecera,
            text=f"HOY · {fecha_hoy}",
            bg=PALETA["papel"],
            fg=PALETA["tinta_tenue"],
            font=self.fuentes["etiqueta_meta"],
        ).pack(side="right", anchor="s")

        # Navegación por pestañas
        notebook = ttk.Notebook(contenedor, style="Ledger.TNotebook")
        notebook.pack(fill="both", expand=True)

    
        tab_movimientos = tk.Frame(
            notebook,
            bg=PALETA["papel"],
            pady=ESPACIADO["md"],
        )
        notebook.add(tab_movimientos, text="Movimientos")

        self.formulario = FormularioGasto(
            tab_movimientos,
            fuentes=self.fuentes,
            al_guardar=self._al_guardar_gasto,
        )
        self.formulario.pack(fill="x", pady=(0, ESPACIADO["md"]))

        self.lista_gastos = ListaGastos(tab_movimientos, fuentes=self.fuentes)
        self.lista_gastos.pack(fill="both", expand=True)


        self.panel_resumen = PanelResumen(notebook, fuentes=self.fuentes)
        notebook.add(self.panel_resumen, text="Resumen mensual")


        self.panel_banco = PanelBanco(
            notebook,
            fuentes=self.fuentes,
            al_sincronizar=self._al_guardar_gasto,
        )
        notebook.add(self.panel_banco, text="Importar banco")
        notebook.bind(
            "<<NotebookTabChanged>>", lambda _e: self.panel_resumen.cargar_resumen()
        )


    def _al_guardar_gasto(self) -> None:
        """Refresca las vistas cuando se registra un nuevo movimiento."""
        self.lista_gastos.cargar_gastos()