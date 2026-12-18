import calendar
from collections.abc import Callable
from datetime import date
import tkinter as tk
from tkinter import ttk

from ui.tokens import ESPACIADO, PALETA, Fuentes
from ui.util_fecha import DIAS_ES, MESES_ES, desplazar_mes


class CalendarioDialogo(tk.Toplevel):
    """Ventana emergente de calendario estilizada y compatible con Wayland."""

    def __init__(
        self,
        parent: tk.Widget,
        fuentes: Fuentes,
        fecha_actual: date,
        al_elegir: Callable[[date], None],
    ) -> None:
        super().__init__(parent)
        self.fuentes = fuentes
        self.fecha_seleccionada = fecha_actual
        self.anio = fecha_actual.year
        self.mes = fecha_actual.month
        self.al_elegir = al_elegir
        self._calendario = calendar.Calendar(firstweekday=0)

        self.title("Elegir fecha")
        self.configure(bg=PALETA["folio"])
        self.resizable(False, False)

        ventana_padre = parent.winfo_toplevel()
        if isinstance(ventana_padre, tk.Wm):
            self.transient(ventana_padre)

        self._construir_interfaz()
        self._dibujar_dias()
        self.update_idletasks()
        x = parent.winfo_rootx()
        y = parent.winfo_rooty() + parent.winfo_height() + 4
        self.geometry(f"+{x}+{y}")

        self.bind("<Escape>", lambda _e: self.destroy())
        self.focus_set()

    def _boton_nav(
        self, parent: tk.Misc, texto: str, comando: Callable[[], None]
    ) -> tk.Button:
        return tk.Button(
            parent,
            text=texto,
            command=comando,
            bg=PALETA["acento"],
            fg=PALETA["blanco"],
            activebackground=PALETA["acento_hover"],
            activeforeground=PALETA["blanco"],
            relief="flat",
            borderwidth=0,
            highlightthickness=0,
            font=self.fuentes["cuerpo_bold"],
            padx=8,
            pady=4,
            cursor="hand2",
        )

    def _construir_interfaz(self) -> None:
        cabecera = tk.Frame(
            self, bg=PALETA["acento"], padx=ESPACIADO["sm"], pady=ESPACIADO["sm"]
        )
        cabecera.pack(fill="x")

        self._boton_nav(cabecera, "‹", lambda: self._mover(-1)).pack(side="left")
        self._lbl_mes = tk.Label(
            cabecera, width=11, bg=PALETA["acento"], fg=PALETA["blanco"],
            font=self.fuentes["cuerpo_bold"],
        )
        self._lbl_mes.pack(side="left")
        self._boton_nav(cabecera, "›", lambda: self._mover(1)).pack(side="left")

        self._boton_nav(cabecera, "›", lambda: self._mover(12)).pack(side="right")
        self._lbl_anio = tk.Label(
            cabecera, width=5, bg=PALETA["acento"], fg=PALETA["blanco"],
            font=self.fuentes["cuerpo_bold"],
        )
        self._lbl_anio.pack(side="right")
        self._boton_nav(cabecera, "‹", lambda: self._mover(-12)).pack(side="right")

        fila_dias = tk.Frame(
            self, bg=PALETA["papel"], padx=ESPACIADO["sm"], pady=ESPACIADO["xs"]
        )
        fila_dias.pack(fill="x")
        for col, letra in enumerate(DIAS_ES):
            tk.Label(
                fila_dias, text=letra, width=4, bg=PALETA["papel"],
                fg=PALETA["tinta_tenue"], font=self.fuentes["etiqueta_meta"],
            ).grid(row=0, column=col)

        self._grilla = tk.Frame(
            self, bg=PALETA["folio"], padx=ESPACIADO["sm"], pady=ESPACIADO["sm"]
        )
        self._grilla.pack()

        pie = tk.Frame(self, bg=PALETA["folio"], padx=ESPACIADO["sm"])
        pie.pack(fill="x", pady=(0, ESPACIADO["sm"]))
        ttk.Button(
            pie, text="Hoy", style="Secundario.TButton",
            command=lambda: self._elegir(date.today()), cursor="hand2",
        ).pack(side="left")
        ttk.Button(
            pie, text="Cerrar", style="Secundario.TButton",
            command=self.destroy, cursor="hand2",
        ).pack(side="right")

    def _dibujar_dias(self) -> None:
        self._lbl_mes.configure(text=MESES_ES[self.mes])
        self._lbl_anio.configure(text=str(self.anio))
        for widget in self._grilla.winfo_children():
            widget.destroy()

        hoy = date.today()
        for fila, semana in enumerate(
            self._calendario.monthdatescalendar(self.anio, self.mes)
        ):
            for col, dia in enumerate(semana):
                es_sel = dia == self.fecha_seleccionada
                if es_sel:
                    bg, fg, fk = PALETA["acento"], PALETA["blanco"], "cuerpo_bold"
                elif dia == hoy:
                    bg, fg, fk = PALETA["fila_sel"], PALETA["acento"], "cuerpo_bold"
                elif dia.month != self.mes:
                    bg, fg, fk = PALETA["folio"], PALETA["deshabilitado_fg"], "cuerpo"
                else:
                    bg, fg, fk = PALETA["folio"], PALETA["tinta"], "cuerpo"

                btn = tk.Button(
                    self._grilla, text=str(dia.day), width=3, pady=4,
                    bg=bg, fg=fg, activebackground=PALETA["fila_sel"],
                    activeforeground=PALETA["acento"], relief="flat",
                    borderwidth=0, highlightthickness=0, font=self.fuentes[fk],
                    cursor="hand2", command=lambda f=dia: self._elegir(f),
                )
                if not es_sel:
                    btn.bind("<Enter>", lambda _e, b=btn: b.configure(bg=PALETA["fila_sel"]))
                    btn.bind("<Leave>", lambda _e, b=btn, c=bg: b.configure(bg=c))
                btn.grid(row=fila, column=col, padx=1, pady=1)

    def _mover(self, delta: int) -> None:
        self.anio, self.mes = desplazar_mes(self.anio, self.mes, delta)
        self._dibujar_dias()

    def _elegir(self, fecha: date) -> None:
        self.al_elegir(fecha)
        self.destroy()
