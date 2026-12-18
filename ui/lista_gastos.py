import tkinter as tk
from tkinter import messagebox, ttk
from typing import Literal

from config import GASTOS_POR_PAGINA_DEFECTO, MONEDA, OPCIONES_POR_PAGINA
from services import gestor_gastos
from ui.componentes.barra_paginacion import BarraPaginacion
from ui.componentes.cabecera_lista import CabeceraLista
from ui.dialogo_categoria import DialogoCategoria
from ui.tokens import ESPACIADO, PALETA, Fuentes

ENCABEZADOS: dict[str, tuple[str, int, Literal["center", "w", "e"]]] = {
    "id": ("#", 42, "center"),
    "fecha": ("FECHA", 96, "center"),
    "categoria": ("CATEGORÍA", 115, "w"),
    "metodo_pago": ("MÉTODO", 130, "w"),
    "descripcion": ("DESCRIPCIÓN", 210, "w"),
    "origen": ("ORIGEN", 80, "center"),
    "monto": ("MONTO", 105, "e"),
}


class ListaGastos(tk.Frame):
    """Libro mayor de gastos con tabla, estado vacío y delegación de cabecera."""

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
        self.categorias_map: dict[str, int] = {
            str(c["nombre"]): int(c["id"]) for c in gestor_gastos.obtener_categorias()
        }
        self.metodos_map: dict[str, int] = {
            str(m["nombre"]): int(m["id"]) for m in gestor_gastos.obtener_metodos_pago()
        }
        self.pagina_actual = 1
        self.por_pagina = GASTOS_POR_PAGINA_DEFECTO
        self._construir_interfaz()
        self.cargar_gastos()

    def _construir_interfaz(self) -> None:
        self.cabecera = CabeceraLista(
            self,
            fuentes=self.fuentes,
            categorias=list(self.categorias_map.keys()),
            metodos=list(self.metodos_map.keys()),
            al_filtrar=self._aplicar_filtros,
            al_limpiar=self._limpiar_filtro,
            al_editar=self._editar_categoria_seleccionada,
            al_eliminar=self._eliminar_seleccionado,
        )
        self.cabecera.pack(fill="x", pady=(0, ESPACIADO["md"]))

        tk.Frame(self, bg=PALETA["borde_suave"], height=1).pack(
            fill="x", pady=(0, ESPACIADO["sm"])
        )

        # Empacar el pie antes que la tabla evita que se oculte al achicar la ventana
        self.paginacion = BarraPaginacion(
            self,
            fuentes=self.fuentes,
            opciones_tamano=OPCIONES_POR_PAGINA,
            tamano_inicial=self.por_pagina,
            al_cambiar_pagina=self._ir_a_pagina,
            al_cambiar_tamano=self._cambiar_tamano_pagina,
        )
        self.paginacion.pack(side="bottom", fill="x", pady=(ESPACIADO["sm"], 0))

        tk.Frame(self, bg=PALETA["borde_suave"], height=1).pack(
            side="bottom", fill="x", pady=(ESPACIADO["sm"], 0)
        )

        self.frame_tabla = tk.Frame(self, bg=PALETA["folio"])
        self.frame_tabla.pack(side="top", fill="both", expand=True)

        self.tabla = ttk.Treeview(
            self.frame_tabla,
            columns=tuple(ENCABEZADOS.keys()),
            show="headings",
            style="Ledger.Treeview",
            selectmode="browse",
        )
        for col, (texto, ancho, alineacion) in ENCABEZADOS.items():
            self.tabla.heading(col, text=texto, anchor=alineacion)
            self.tabla.column(col, width=ancho, anchor=alineacion)

        self.tabla.tag_configure("par", background=PALETA["fila_par"])
        self.tabla.tag_configure("impar", background=PALETA["folio"])
        self.tabla.bind("<<TreeviewSelect>>", self._al_seleccionar)
        self.tabla.bind("<Double-1>", lambda _e: self._editar_categoria_seleccionada())

        scrollbar = ttk.Scrollbar(
            self.frame_tabla, orient="vertical", command=self.tabla.yview
        )
        self.tabla.configure(yscrollcommand=scrollbar.set)
        self.tabla.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.lbl_vacio = tk.Label(
            self.frame_tabla,
            text="No hay movimientos que coincidan con los filtros.",
            bg=PALETA["folio"],
            fg=PALETA["tinta_tenue"],
            font=self.fuentes["cuerpo"],
        )

    def _al_seleccionar(self, _evento: object) -> None:
        self.cabecera.habilitar_acciones(bool(self.tabla.selection()))

    def cargar_gastos(self) -> None:
        """Recarga el libro mayor usando los filtros y el total del servicio."""
        mes = self.cabecera.obtener_mes()
        cat_nombre = self.cabecera.obtener_categoria()
        met_nombre = self.cabecera.obtener_metodo()
        cat_id = self.categorias_map.get(cat_nombre) if cat_nombre else None
        met_id = self.metodos_map.get(met_nombre) if met_nombre else None
        try:
            resultado = gestor_gastos.obtener_gastos_con_total(
                mes=mes,
                categoria_id=cat_id,
                metodo_pago_id=met_id,
                pagina=self.pagina_actual,
                por_pagina=self.por_pagina,
            )
        except ValueError as error:
            messagebox.showerror("Filtro inválido", str(error))
            return

        for fila in self.tabla.get_children():
            self.tabla.delete(fila)

        gastos = resultado["gastos"]
        for indice, gasto in enumerate(gastos):
            etiqueta = "par" if indice % 2 == 0 else "impar"
            origen = "Banco" if gasto["origen"] == "banco" else "Manual"
            self.tabla.insert(
                "",
                tk.END,
                tags=(etiqueta,),
                values=(
                    gasto["id"],
                    gasto["fecha"],
                    gasto["categoria"],
                    gasto["metodo_pago"],
                    gasto["descripcion"] or "—",
                    origen,
                    f"{MONEDA}{gasto['monto']:,.2f}",
                ),
            )

        cantidad = int(resultado["cantidad"])
        self.pagina_actual = int(resultado["pagina"])
        total_paginas = int(resultado["total_paginas"])

        self.cabecera.actualizar_totales(
            mes, cantidad, float(resultado["total"]),
            categoria=cat_nombre, metodo=met_nombre,
        )
        self.paginacion.actualizar(
            pagina=self.pagina_actual,
            total_paginas=total_paginas,
            cantidad=cantidad,
            por_pagina=self.por_pagina,
        )
        self.tabla.yview_moveto(0.0)
        if cantidad == 0:
            self.lbl_vacio.place(relx=0.5, rely=0.55, anchor="center")
        else:
            self.lbl_vacio.place_forget()

    def _aplicar_filtros(self) -> None:
        self.pagina_actual = 1
        self.cargar_gastos()

    def _ir_a_pagina(self, pagina: int) -> None:
        self.pagina_actual = pagina
        self.cargar_gastos()

    def _cambiar_tamano_pagina(self, por_pagina: int) -> None:
        self.por_pagina = por_pagina
        self.pagina_actual = 1
        self.cargar_gastos()

    def _limpiar_filtro(self) -> None:
        self.cabecera.limpiar_filtros()
        self.pagina_actual = 1
        self.cargar_gastos()

    def _editar_categoria_seleccionada(self) -> None:
        seleccion = self.tabla.selection()
        if not seleccion:
            return
        valores = self.tabla.item(seleccion[0], "values")
        gasto_id = int(valores[0])
        categoria_actual = str(valores[2])
        resumen = f"#{gasto_id} · {valores[4]} ({valores[6]})"

        dialogo = DialogoCategoria(
            self,
            fuentes=self.fuentes,
            categorias=list(self.categorias_map.keys()),
            categoria_actual=categoria_actual,
            resumen_movimiento=resumen,
        )
        self.wait_window(dialogo)
        nueva = dialogo.categoria_seleccionada
        if not nueva or nueva == categoria_actual:
            return

        try:
            gestor_gastos.cambiar_categoria_gasto(gasto_id, self.categorias_map[nueva])
        except ValueError as error:
            messagebox.showerror("Error al actualizar", str(error))
            return
        self.cargar_gastos()

    def _eliminar_seleccionado(self) -> None:
        seleccion = self.tabla.selection()
        if not seleccion:
            return
        valores = self.tabla.item(seleccion[0], "values")
        gasto_id = int(valores[0])
        if messagebox.askyesno(
            "Confirmar eliminación",
            f"¿Eliminar el movimiento #{gasto_id} ({valores[6]})?",
        ):
            gestor_gastos.borrar_gasto(gasto_id)
            self.cargar_gastos()
