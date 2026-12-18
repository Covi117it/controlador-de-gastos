from collections.abc import Callable
import tkinter as tk
from tkinter import ttk

from config import MONEDA
from services import gestor_gastos
from ui.componentes.controles import crear_input
from ui.selector_fecha import SelectorFecha
from ui.tokens import ESPACIADO, PALETA, Fuentes


class FormularioGasto(tk.Frame):
    """Tarjeta para registrar un nuevo gasto delegando validaciones al servicio."""

    def __init__(
        self,
        parent: tk.Misc,
        fuentes: Fuentes,
        al_guardar: Callable[[], None],
    ) -> None:
        super().__init__(
            parent,
            bg=PALETA["folio"],
            highlightbackground=PALETA["borde_suave"],
            highlightthickness=1,
            padx=ESPACIADO["lg"],
            pady=ESPACIADO["md"],
        )
        self.fuentes = fuentes
        self.al_guardar = al_guardar

        self.categorias_map: dict[str, int] = {
            c["nombre"]: c["id"] for c in gestor_gastos.obtener_categorias()
        }
        self.metodos_map: dict[str, int] = {
            m["nombre"]: m["id"] for m in gestor_gastos.obtener_metodos_pago()
        }
        self._construir_interfaz()

    def _crear_combo(self, valores: list[str], ancho: int) -> ttk.Combobox:
        combo = ttk.Combobox(
            self,
            values=valores,
            state="readonly",
            style="Ledger.TCombobox",
            width=ancho,
        )
        if valores:
            combo.current(0)
        combo.bind("<<ComboboxSelected>>", lambda _e: combo.selection_clear())
        return combo

    def _etiqueta(self, texto: str, color: str = "tinta_sec") -> tk.Label:
        return tk.Label(
            self,
            text=texto,
            bg=PALETA["folio"],
            fg=PALETA[color],
            font=self.fuentes["etiqueta_meta"],
        )

    def _construir_interfaz(self) -> None:
        self._etiqueta("NUEVO MOVIMIENTO", "tinta_tenue").grid(
            row=0, column=0, columnspan=4, sticky="w", pady=(0, ESPACIADO["sm"])
        )

        etiquetas = (f"MONTO ({MONEDA})", "FECHA", "CATEGORÍA", "MÉTODO DE PAGO")
        for col, texto in enumerate(etiquetas):
            self._etiqueta(texto).grid(
                row=1, column=col, sticky="w", padx=(0, ESPACIADO["md"]), pady=(0, 4)
            )

        self.entry_monto = crear_input(self, ancho=12, fuente=self.fuentes["monto_input"])
        self.entry_monto.grid(
            row=2, column=0, sticky="ew", padx=(0, ESPACIADO["md"]), ipady=5
        )

        self.entry_fecha = SelectorFecha(self, fuentes=self.fuentes)
        self.entry_fecha.grid(
            row=2, column=1, sticky="ew", padx=(0, ESPACIADO["md"])
        )

        self.combo_categoria = self._crear_combo(list(self.categorias_map.keys()), 16)
        self.combo_categoria.grid(
            row=2, column=2, sticky="ew", padx=(0, ESPACIADO["md"])
        )

        self.combo_metodo = self._crear_combo(list(self.metodos_map.keys()), 18)
        self.combo_metodo.grid(row=2, column=3, sticky="ew")

        self._etiqueta("DESCRIPCIÓN (OPCIONAL)").grid(
            row=3, column=0, columnspan=3, sticky="w", pady=(ESPACIADO["md"], 4)
        )

        self.entry_descripcion = crear_input(self, ancho=40, fuente=self.fuentes["cuerpo"])
        self.entry_descripcion.grid(
            row=4, column=0, columnspan=3, sticky="ew",
            padx=(0, ESPACIADO["md"]), ipady=7,
        )

        ttk.Button(
            self,
            text="Registrar gasto",
            style="Primario.TButton",
            command=self._guardar,
            cursor="hand2",
        ).grid(row=4, column=3, sticky="ew")

        self.lbl_estado = tk.Label(
            self,
            text="",
            bg=PALETA["folio"],
            fg=PALETA["tinta_sec"],
            font=self.fuentes["etiqueta"],
        )
        self.lbl_estado.grid(
            row=5, column=0, columnspan=4, sticky="w", pady=(ESPACIADO["sm"], 0)
        )

        for col in range(4):
            self.columnconfigure(col, weight=1)

        self.entry_monto.bind("<Return>", lambda _e: self._guardar())
        self.entry_descripcion.bind("<Return>", lambda _e: self._guardar())

    def _mostrar_estado(self, texto: str, es_error: bool = False) -> None:
        color = PALETA["peligro"] if es_error else PALETA["acento"]
        self.lbl_estado.configure(text=texto, fg=color)

    def _guardar(self) -> None:
        try:
            gestor_gastos.registrar_gasto(
                fecha=self.entry_fecha.get(),
                monto=self.entry_monto.get(),
                categoria_id=self.categorias_map[self.combo_categoria.get()],
                metodo_pago_id=self.metodos_map[self.combo_metodo.get()],
                descripcion=self.entry_descripcion.get(),
            )
        except ValueError as error:
            self._mostrar_estado(str(error), es_error=True)
            self.entry_monto.focus_set()
            return

        self.entry_monto.delete(0, tk.END)
        self.entry_descripcion.delete(0, tk.END)
        self.entry_monto.focus_set()
        self._mostrar_estado("Movimiento registrado correctamente.", es_error=False)
        self.al_guardar()
