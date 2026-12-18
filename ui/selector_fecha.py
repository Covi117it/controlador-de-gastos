from collections.abc import Callable
from datetime import date
import tkinter as tk

from ui.calendario_dialogo import CalendarioDialogo
from ui.tokens import PALETA, Fuentes


class SelectorFecha(tk.Frame):
    """Campo de fecha clicable que abre un calendario personalizado."""

    def __init__(
        self,
        parent: tk.Misc,
        fuentes: Fuentes,
        fecha_inicial: date | None = None,
        formato: str = "%Y-%m-%d",
        permitir_vacio: bool = False,
        placeholder: str = "",
        ancho: int | None = None,
        al_cambiar: Callable[[], None] | None = None,
    ) -> None:
        super().__init__(
            parent,
            bg=PALETA["campo"],
            highlightthickness=1,
            highlightbackground=PALETA["borde_suave"],
            padx=10,
            pady=6,
            cursor="hand2",
        )
        self.fuentes = fuentes
        self._formato = formato
        self._permitir_vacio = permitir_vacio
        self._placeholder = placeholder
        self._al_cambiar = al_cambiar
        self._fecha: date | None = (
            fecha_inicial if permitir_vacio else (fecha_inicial or date.today())
        )
        self._dialogo: CalendarioDialogo | None = None

        self._lbl_fecha = tk.Label(
            self,
            bg=PALETA["campo"],
            font=self.fuentes["cifra_tabla"],
            anchor="w",
            cursor="hand2",
            **({"width": ancho} if ancho is not None else {}),
        )
        self._lbl_fecha.pack(side="left")
        self._actualizar_etiqueta()

        lbl_flecha = tk.Label(
            self,
            text="▾",
            bg=PALETA["campo"],
            fg=PALETA["tinta_sec"],
            font=self.fuentes["cuerpo"],
            cursor="hand2",
        )
        lbl_flecha.pack(side="right")

        for widget in (self, self._lbl_fecha, lbl_flecha):
            widget.bind("<Button-1>", lambda _e: self._abrir_calendario())

    def get(self) -> str:
        """Devuelve la fecha seleccionada en el formato configurado o '' si está vacía."""
        return self._fecha.strftime(self._formato) if self._fecha else ""

    def set_fecha(self, nueva_fecha: date) -> None:
        """Actualiza la fecha mostrada sin disparar el callback de cambio."""
        self._fecha = nueva_fecha
        self._actualizar_etiqueta()

    def limpiar(self) -> None:
        """Limpia la fecha seleccionada cuando el selector permite estado vacío."""
        if not self._permitir_vacio:
            return
        self._fecha = None
        self._actualizar_etiqueta()

    def _actualizar_etiqueta(self) -> None:
        if self._fecha is not None:
            self._lbl_fecha.configure(
                text=self._fecha.strftime(self._formato),
                fg=PALETA["tinta"],
            )
        else:
            self._lbl_fecha.configure(
                text=self._placeholder,
                fg=PALETA["tinta_tenue"],
            )

    def _al_elegir_fecha(self, nueva_fecha: date) -> None:
        self.set_fecha(nueva_fecha)
        if self._al_cambiar is not None:
            self._al_cambiar()

    def _abrir_calendario(self) -> None:
        if self._dialogo is not None and self._dialogo.winfo_exists():
            self._dialogo.lift()
            return

        self._dialogo = CalendarioDialogo(
            self,
            fuentes=self.fuentes,
            fecha_actual=self._fecha or date.today(),
            al_elegir=self._al_elegir_fecha,
        )
