from collections.abc import Callable
import threading
import tkinter as tk
from tkinter import ttk
from typing import Any

from services.importador_pdf import importar_comprobantes_pdf
from ui.selector_archivos import hay_selector_nativo, seleccionar_pdfs
from ui.tokens import ESPACIADO, PALETA, Fuentes


class TarjetaPdf(tk.Frame):
    """Tarjeta secundaria para importar comprobantes PDF de transferencias."""

    def __init__(
        self,
        parent: tk.Misc,
        fuentes: Fuentes,
        al_importar: Callable[[], None],
    ) -> None:
        super().__init__(
            parent,
            bg=PALETA["folio"],
            highlightbackground=PALETA["borde_suave"],
            highlightthickness=1,
            padx=ESPACIADO["lg"],
            pady=ESPACIADO["lg"],
        )
        self.fuentes = fuentes
        self.al_importar = al_importar
        self._importando = False
        self._construir_interfaz()

    def _construir_interfaz(self) -> None:
        tk.Label(
            self,
            text="BANCO POPULAR · COMPROBANTE PDF",
            bg=PALETA["folio"],
            fg=PALETA["tinta_tenue"],
            font=self.fuentes["etiqueta_meta"],
        ).pack(anchor="w")

        tk.Label(
            self,
            text="Importar transferencias desde PDF",
            bg=PALETA["folio"],
            fg=PALETA["tinta"],
            font=self.fuentes["titulo_seccion"],
        ).pack(anchor="w", pady=(2, 4))

        tk.Label(
            self,
            text=(
                "Selecciona uno o varios comprobantes de transferencia. "
                "Se guardan con su fecha real, incluyen el impuesto DGII "
                "y omiten duplicados usando el número de referencia."
            ),
            bg=PALETA["folio"],
            fg=PALETA["tinta_sec"],
            font=self.fuentes["cuerpo"],
            wraplength=680,
            justify="left",
        ).pack(anchor="w", pady=(0, ESPACIADO["md"]))

        fila = tk.Frame(self, bg=PALETA["folio"])
        fila.pack(fill="x")

        self.btn_importar = ttk.Button(
            fila,
            text="Seleccionar PDF...",
            style="Secundario.TButton",
            command=self._seleccionar_y_importar,
            cursor="hand2",
        )
        self.btn_importar.pack(side="left", padx=(0, ESPACIADO["md"]))

        self.lbl_estado = tk.Label(
            fila,
            text="Listo para importar comprobantes.",
            bg=PALETA["folio"],
            fg=PALETA["tinta_tenue"],
            font=self.fuentes["etiqueta"],
            wraplength=520,
            justify="left",
        )
        self.lbl_estado.pack(side="left")

    def _seleccionar_y_importar(self) -> None:
        if self._importando:
            return
        self._importando = True
        self.btn_importar.configure(state="disabled", text="Seleccionando...")

        if hay_selector_nativo():
            threading.Thread(target=self._abrir_selector_nativo, daemon=True).start()
            return

        rutas = seleccionar_pdfs()
        self._procesar_seleccion(rutas)

    def _abrir_selector_nativo(self) -> None:
        rutas = seleccionar_pdfs(usar_tk=False)
        self.after(0, self._procesar_seleccion, rutas)

    def _procesar_seleccion(self, rutas: tuple[str, ...]) -> None:
        if not self.winfo_exists():
            return
        if not rutas:
            self.btn_importar.configure(state="normal", text="Seleccionar PDF...")
            self._importando = False
            return

        self.btn_importar.configure(state="disabled", text="Importando...")
        self.lbl_estado.configure(
            text=f"Leyendo {len(rutas)} comprobante(s)...",
            fg=PALETA["tinta_sec"],
        )
        threading.Thread(
            target=self._ejecutar_en_hilo, args=(rutas,), daemon=True
        ).start()

    def _ejecutar_en_hilo(self, rutas: tuple[str, ...]) -> None:
        try:
            resumen = importar_comprobantes_pdf(rutas)
            self.after(0, self._finalizar_exito, resumen)
        except Exception as error:
            self.after(0, self._finalizar_error, str(error))

    def _finalizar_exito(self, resumen: dict[str, Any]) -> None:
        if not self.winfo_exists():
            return
        imp = int(resumen.get("importados", 0))
        dup = int(resumen.get("duplicados", 0))
        err = int(resumen.get("errores", 0))
        mensaje = f"{imp} importado(s) · {dup} duplicado(s) · {err} error(es)."
        detalles: list[str] = resumen.get("detalle_errores") or []
        if detalles:
            mensaje = f"{mensaje} ({detalles[0]})"

        color = PALETA["peligro"] if err and not imp else PALETA["acento"]
        self.lbl_estado.configure(text=mensaje, fg=color)
        self.btn_importar.configure(state="normal", text="Seleccionar PDF...")
        self._importando = False
        if imp > 0:
            self.al_importar()

    def _finalizar_error(self, mensaje: str) -> None:
        if not self.winfo_exists():
            return
        self.lbl_estado.configure(text=f"Error: {mensaje}", fg=PALETA["peligro"])
        self.btn_importar.configure(state="normal", text="Seleccionar PDF...")
        self._importando = False
