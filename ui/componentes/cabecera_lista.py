from collections.abc import Callable
import tkinter as tk
from tkinter import ttk

from config import MONEDA
from ui.selector_fecha import SelectorFecha
from ui.tokens import ESPACIADO, PALETA, Fuentes

TODAS_CATEGORIAS = "Todas"
TODOS_METODOS = "Todos"


class CabeceraLista(tk.Frame):
    """Barra superior del libro mayor: total del período, acciones y filtros."""

    def __init__(
        self,
        parent: tk.Misc,
        fuentes: Fuentes,
        categorias: list[str],
        metodos: list[str],
        al_filtrar: Callable[[], None],
        al_limpiar: Callable[[], None],
        al_editar: Callable[[], None],
        al_eliminar: Callable[[], None],
    ) -> None:
        super().__init__(parent, bg=PALETA["folio"])
        self.fuentes = fuentes

        # Fila 1: cifra principal (foco) a la izquierda, acciones sobre fila a la derecha
        fila_superior = tk.Frame(self, bg=PALETA["folio"])
        fila_superior.pack(fill="x")

        bloque_total = tk.Frame(fila_superior, bg=PALETA["folio"])
        bloque_total.pack(side="left")

        self.lbl_periodo = tk.Label(
            bloque_total,
            text="TOTAL DEL PERÍODO · 0 MOVIMIENTOS",
            bg=PALETA["folio"],
            fg=PALETA["tinta_tenue"],
            font=fuentes["etiqueta_meta"],
        )
        self.lbl_periodo.pack(anchor="w")

        self.lbl_total = tk.Label(
            bloque_total,
            text=f"{MONEDA}0.00",
            bg=PALETA["folio"],
            fg=PALETA["tinta"],
            font=fuentes["cifra_hero"],
        )
        self.lbl_total.pack(anchor="w")

        acciones = tk.Frame(fila_superior, bg=PALETA["folio"])
        acciones.pack(side="right", anchor="s")

        self.btn_editar = ttk.Button(
            acciones,
            text="Categoría",
            style="Secundario.TButton",
            command=al_editar,
            state="disabled",
            cursor="hand2",
        )
        self.btn_editar.pack(side="left", padx=(0, ESPACIADO["xs"]))

        self.btn_eliminar = ttk.Button(
            acciones,
            text="Eliminar",
            style="Peligro.TButton",
            command=al_eliminar,
            state="disabled",
            cursor="hand2",
        )
        self.btn_eliminar.pack(side="left")

        # Fila 2: barra compacta de filtros (cabe cómodamente en 860px mínimos)
        filtros = tk.Frame(self, bg=PALETA["folio"])
        filtros.pack(fill="x", pady=(ESPACIADO["sm"], 0))

        self._etiqueta_filtro(filtros, "MES")
        self.selector_mes = SelectorFecha(
            filtros,
            fuentes=fuentes,
            formato="%Y-%m",
            permitir_vacio=True,
            placeholder="YYYY-MM",
            ancho=8,
            al_cambiar=al_filtrar,
        )
        self.selector_mes.pack(side="left", padx=(0, ESPACIADO["md"]))

        self._etiqueta_filtro(filtros, "CATEGORÍA")
        self.combo_categoria = self._crear_combo_filtro(
            filtros, [TODAS_CATEGORIAS, *categorias], ancho=14, al_filtrar=al_filtrar
        )
        self.combo_categoria.pack(side="left", padx=(0, ESPACIADO["md"]))

        self._etiqueta_filtro(filtros, "MÉTODO")
        self.combo_metodo = self._crear_combo_filtro(
            filtros, [TODOS_METODOS, *metodos], ancho=16, al_filtrar=al_filtrar
        )
        self.combo_metodo.pack(side="left", padx=(0, ESPACIADO["md"]))

        ttk.Button(
            filtros,
            text="Filtrar",
            style="Secundario.TButton",
            command=al_filtrar,
            cursor="hand2",
        ).pack(side="left", padx=(0, ESPACIADO["xs"]))

        ttk.Button(
            filtros,
            text="Todos",
            style="Secundario.TButton",
            command=al_limpiar,
            cursor="hand2",
        ).pack(side="left")

    def _etiqueta_filtro(self, parent: tk.Misc, texto: str) -> None:
        tk.Label(
            parent,
            text=texto,
            bg=PALETA["folio"],
            fg=PALETA["tinta_tenue"],
            font=self.fuentes["etiqueta_meta"],
        ).pack(side="left", padx=(0, ESPACIADO["xs"]))

    def _crear_combo_filtro(
        self,
        parent: tk.Misc,
        valores: list[str],
        ancho: int,
        al_filtrar: Callable[[], None],
    ) -> ttk.Combobox:
        combo = ttk.Combobox(
            parent,
            values=valores,
            state="readonly",
            style="Ledger.TCombobox",
            width=ancho,
        )
        combo.current(0)

        def _al_seleccionar(_evento: object) -> None:
            combo.selection_clear()
            al_filtrar()

        combo.bind("<<ComboboxSelected>>", _al_seleccionar)
        return combo

    def obtener_mes(self) -> str | None:
        return self.selector_mes.get() or None

    def obtener_categoria(self) -> str | None:
        valor = self.combo_categoria.get().strip()
        return None if not valor or valor == TODAS_CATEGORIAS else valor

    def obtener_metodo(self) -> str | None:
        valor = self.combo_metodo.get().strip()
        return None if not valor or valor == TODOS_METODOS else valor

    def limpiar_filtros(self) -> None:
        self.selector_mes.limpiar()
        self.combo_categoria.current(0)
        self.combo_metodo.current(0)

    def actualizar_totales(
        self,
        mes: str | None,
        cantidad: int,
        total: float,
        categoria: str | None = None,
        metodo: str | None = None,
    ) -> None:
        partes = [f"MES {mes}" if mes else "HISTÓRICO COMPLETO"]
        if categoria:
            partes.append(categoria.upper())
        if metodo:
            partes.append(metodo.upper())
        palabra = "MOVIMIENTO" if cantidad == 1 else "MOVIMIENTOS"
        partes.append(f"{cantidad} {palabra}")
        self.lbl_periodo.configure(text=" · ".join(partes))
        self.lbl_total.configure(text=f"{MONEDA}{total:,.2f}")
        self.habilitar_acciones(False)

    def habilitar_acciones(self, activo: bool) -> None:
        estado = "normal" if activo else "disabled"
        self.btn_editar.configure(state=estado)
        self.btn_eliminar.configure(state=estado)
