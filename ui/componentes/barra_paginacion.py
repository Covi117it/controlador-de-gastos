from collections.abc import Callable
import tkinter as tk
from tkinter import ttk

from ui.tokens import ESPACIADO, PALETA, Fuentes


class BarraPaginacion(tk.Frame):
    """Pie de página del libro mayor con rango visible, tamaño de página y navegación."""

    def __init__(
        self,
        parent: tk.Misc,
        fuentes: Fuentes,
        opciones_tamano: tuple[int, ...],
        tamano_inicial: int,
        al_cambiar_pagina: Callable[[int], None],
        al_cambiar_tamano: Callable[[int], None],
    ) -> None:
        super().__init__(parent, bg=PALETA["folio"])
        self._al_cambiar_pagina = al_cambiar_pagina
        self._al_cambiar_tamano = al_cambiar_tamano
        self._pagina_actual = 1
        self._total_paginas = 1

        # Izquierda: resumen del rango visible (metadato discreto)
        self.lbl_rango = tk.Label(
            self,
            text="SIN MOVIMIENTOS",
            bg=PALETA["folio"],
            fg=PALETA["tinta_tenue"],
            font=fuentes["etiqueta_meta"],
        )
        self.lbl_rango.pack(side="left")

        # Derecha: controles de navegación
        controles = tk.Frame(self, bg=PALETA["folio"])
        controles.pack(side="right")

        self.btn_primera = self._crear_boton(
            controles, "«", ancho=3, comando=lambda: self._ir_a(1)
        )
        self.btn_primera.pack(side="left", padx=(0, ESPACIADO["xs"]))

        self.btn_anterior = self._crear_boton(
            controles, "‹ Anterior", comando=lambda: self._ir_a(self._pagina_actual - 1)
        )
        self.btn_anterior.pack(side="left", padx=(0, ESPACIADO["sm"]))

        self.lbl_pagina = tk.Label(
            controles,
            text="1 / 1",
            bg=PALETA["folio"],
            fg=PALETA["tinta"],
            font=fuentes["cifra_tabla"],
            width=7,
            anchor="center",
        )
        self.lbl_pagina.pack(side="left", padx=(0, ESPACIADO["sm"]))

        self.btn_siguiente = self._crear_boton(
            controles, "Siguiente ›", comando=lambda: self._ir_a(self._pagina_actual + 1)
        )
        self.btn_siguiente.pack(side="left", padx=(0, ESPACIADO["xs"]))

        self.btn_ultima = self._crear_boton(
            controles, "»", ancho=3, comando=lambda: self._ir_a(self._total_paginas)
        )
        self.btn_ultima.pack(side="left")

        # Selector de filas por página a la izquierda de los botones
        tk.Label(
            self,
            text="FILAS",
            bg=PALETA["folio"],
            fg=PALETA["tinta_tenue"],
            font=fuentes["etiqueta_meta"],
        ).pack(side="right", padx=(0, ESPACIADO["xs"]))

        valores = [str(opcion) for opcion in opciones_tamano]
        self.combo_tamano = ttk.Combobox(
            self,
            values=valores,
            state="readonly",
            style="Ledger.TCombobox",
            width=4,
        )
        self.combo_tamano.set(str(tamano_inicial))
        self.combo_tamano.bind("<<ComboboxSelected>>", self._on_tamano_seleccionado)
        self.combo_tamano.pack(side="right", padx=(0, ESPACIADO["md"]))

    def _crear_boton(
        self,
        parent: tk.Misc,
        texto: str,
        comando: Callable[[], None],
        ancho: int | None = None,
    ) -> ttk.Button:
        opciones: dict[str, object] = {
            "text": texto,
            "style": "Secundario.TButton",
            "command": comando,
            "cursor": "hand2",
        }
        if ancho is not None:
            opciones["width"] = ancho
        return ttk.Button(parent, **opciones)  # type: ignore[arg-type]

    def _ir_a(self, pagina: int) -> None:
        if 1 <= pagina <= self._total_paginas and pagina != self._pagina_actual:
            self._al_cambiar_pagina(pagina)

    def _on_tamano_seleccionado(self, _evento: object) -> None:
        self.combo_tamano.selection_clear()
        self._al_cambiar_tamano(int(self.combo_tamano.get()))

    def _fijar_estado(self, boton: ttk.Button, habilitado: bool) -> None:
        boton.configure(
            state="normal" if habilitado else "disabled",
            cursor="hand2" if habilitado else "",
        )

    def actualizar(
        self, pagina: int, total_paginas: int, cantidad: int, por_pagina: int
    ) -> None:
        """Sincroniza etiquetas y estados de los botones con la página actual."""
        self._pagina_actual = pagina
        self._total_paginas = max(1, total_paginas)

        if cantidad == 0:
            self.lbl_rango.configure(text="SIN MOVIMIENTOS")
        else:
            inicio = (pagina - 1) * por_pagina + 1
            fin = min(pagina * por_pagina, cantidad)
            self.lbl_rango.configure(text=f"MOSTRANDO {inicio}–{fin} DE {cantidad}")

        self.lbl_pagina.configure(text=f"{pagina} / {self._total_paginas}")

        hay_anterior = cantidad > 0 and pagina > 1
        hay_siguiente = cantidad > 0 and pagina < self._total_paginas
        self._fijar_estado(self.btn_primera, hay_anterior)
        self._fijar_estado(self.btn_anterior, hay_anterior)
        self._fijar_estado(self.btn_siguiente, hay_siguiente)
        self._fijar_estado(self.btn_ultima, hay_siguiente)