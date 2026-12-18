import tkinter as tk
from tkinter import ttk

from ui.tokens import ESPACIADO, PALETA, Fuentes


class DialogoCategoria(tk.Toplevel):
    """Diálogo modal compacto para cambiar la categoría de un movimiento."""

    def __init__(
        self,
        parent: tk.Misc,
        fuentes: Fuentes,
        categorias: list[str],
        categoria_actual: str,
        resumen_movimiento: str,
    ) -> None:
        super().__init__(parent)
        self.title("Cambiar categoría")
        self.configure(bg=PALETA["papel"])
        self.resizable(False, False)
        self.categoria_seleccionada: str | None = None

        contenedor = tk.Frame(
            self,
            bg=PALETA["folio"],
            highlightbackground=PALETA["borde_suave"],
            highlightthickness=1,
            padx=ESPACIADO["lg"],
            pady=ESPACIADO["lg"],
        )
        contenedor.pack(fill="both", expand=True, padx=ESPACIADO["md"], pady=ESPACIADO["md"])

        tk.Label(
            contenedor,
            text="MOVIMIENTO",
            bg=PALETA["folio"],
            fg=PALETA["tinta_tenue"],
            font=fuentes["etiqueta_meta"],
        ).pack(anchor="w")

        tk.Label(
            contenedor,
            text=resumen_movimiento,
            bg=PALETA["folio"],
            fg=PALETA["tinta"],
            font=fuentes["cuerpo_bold"],
            wraplength=320,
            justify="left",
        ).pack(anchor="w", pady=(2, ESPACIADO["md"]))

        tk.Label(
            contenedor,
            text="NUEVA CATEGORÍA",
            bg=PALETA["folio"],
            fg=PALETA["tinta_tenue"],
            font=fuentes["etiqueta_meta"],
        ).pack(anchor="w", pady=(0, ESPACIADO["xs"]))

        self.combo = ttk.Combobox(
            contenedor,
            values=categorias,
            state="readonly",
            style="Ledger.TCombobox",
            width=28,
        )
        if categoria_actual in categorias:
            self.combo.current(categorias.index(categoria_actual))
        elif categorias:
            self.combo.current(0)
        self.combo.pack(fill="x", pady=(0, ESPACIADO["lg"]))
        self.combo.bind("<<ComboboxSelected>>", lambda _e: self.combo.selection_clear())

        tk.Frame(contenedor, bg=PALETA["borde_suave"], height=1).pack(
            fill="x", pady=(0, ESPACIADO["md"])
        )

        botones = tk.Frame(contenedor, bg=PALETA["folio"])
        botones.pack(fill="x")

        ttk.Button(
            botones,
            text="Guardar",
            style="Primario.TButton",
            command=self._confirmar,
            cursor="hand2",
        ).pack(side="right")

        ttk.Button(
            botones,
            text="Cancelar",
            style="Secundario.TButton",
            command=self.destroy,
            cursor="hand2",
        ).pack(side="right", padx=(0, ESPACIADO["sm"]))

        self.bind("<Return>", lambda _e: self._confirmar())
        self.bind("<Escape>", lambda _e: self.destroy())

        self.transient(parent.winfo_toplevel())
        self.grab_set()
        self._centrar_en(parent.winfo_toplevel())
        self.combo.focus_set()

    def _centrar_en(self, ventana: tk.Misc) -> None:
        self.update_idletasks()
        x = ventana.winfo_rootx() + (ventana.winfo_width() - self.winfo_width()) // 2
        y = ventana.winfo_rooty() + (ventana.winfo_height() - self.winfo_height()) // 2
        self.geometry(f"+{max(0, x)}+{max(0, y)}")

    def _confirmar(self) -> None:
        self.categoria_seleccionada = self.combo.get().strip() or None
        self.destroy()
