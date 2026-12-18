import tkinter as tk
from tkinter import ttk

from ui.tokens import ESPACIADO, PALETA, Fuentes, obtener_fuentes

__all__ = ["ESPACIADO", "PALETA", "Fuentes", "aplicar_tema", "obtener_fuentes"]


def _configurar_combobox(root: tk.Tk, style: ttk.Style, fuentes: Fuentes) -> None:
    style.configure(
        "Ledger.TCombobox",
        fieldbackground=PALETA["campo"],
        background=PALETA["campo"],
        foreground=PALETA["tinta"],
        bordercolor=PALETA["borde_suave"],
        lightcolor=PALETA["campo"],
        darkcolor=PALETA["campo"],
        arrowcolor=PALETA["tinta_sec"],
        padding=(8, 6),
        font=fuentes["cuerpo"],
    )
    style.map(
        "Ledger.TCombobox",
        fieldbackground=[("readonly", PALETA["campo"]), ("focus", PALETA["campo"])],
        foreground=[
            ("readonly", "focus", PALETA["tinta"]),
            ("readonly", PALETA["tinta"]),
            ("focus", PALETA["tinta"]),
        ],
        selectbackground=[
            ("readonly", "focus", PALETA["campo"]),
            ("readonly", PALETA["campo"]),
        ],
        selectforeground=[
            ("readonly", "focus", PALETA["tinta"]),
            ("readonly", PALETA["tinta"]),
        ],
        bordercolor=[("focus", PALETA["borde_suave"])],
    )
    root.option_add("*TCombobox*Listbox.background", PALETA["folio"])
    root.option_add("*TCombobox*Listbox.foreground", PALETA["tinta"])
    root.option_add("*TCombobox*Listbox.selectBackground", PALETA["fila_sel"])
    root.option_add("*TCombobox*Listbox.selectForeground", PALETA["acento"])
    root.option_add("*TCombobox*Listbox.font", fuentes["cuerpo"])


def _configurar_botones(style: ttk.Style, fuentes: Fuentes) -> None:
    style.configure(
        "Primario.TButton",
        background=PALETA["acento"],
        foreground=PALETA["blanco"],
        focuscolor=PALETA["acento"],
        borderwidth=0,
        padding=(16, 8),
        font=fuentes["cuerpo_bold"],
    )
    style.map("Primario.TButton", background=[("active", PALETA["acento_hover"])])

    style.configure(
        "Secundario.TButton",
        background=PALETA["campo"],
        foreground=PALETA["tinta"],
        focuscolor=PALETA["campo"],
        bordercolor=PALETA["borde_suave"],
        borderwidth=1,
        padding=(12, 6),
        font=fuentes["etiqueta"],
    )
    style.map(
        "Secundario.TButton",
        background=[
            ("disabled", PALETA["deshabilitado_bg"]),
            ("active", PALETA["borde_suave"]),
        ],
        foreground=[("disabled", PALETA["deshabilitado_fg"])],
    )

    style.configure(
        "Peligro.TButton",
        background=PALETA["folio"],
        foreground=PALETA["peligro"],
        focuscolor=PALETA["folio"],
        bordercolor=PALETA["borde_suave"],
        borderwidth=1,
        padding=(12, 6),
        font=fuentes["etiqueta"],
    )
    style.map(
        "Peligro.TButton",
        background=[
            ("disabled", PALETA["deshabilitado_bg"]),
            ("active", PALETA["peligro"]),
        ],
        foreground=[
            ("disabled", PALETA["deshabilitado_fg"]),
            ("active", PALETA["blanco"]),
        ],
    )


def aplicar_tema(root: tk.Tk) -> Fuentes:
    """Configura el tema ttk global de la aplicación y devuelve las fuentes."""
    root.configure(bg=PALETA["papel"])
    fuentes = obtener_fuentes()

    style = ttk.Style(root)
    style.theme_use("clam")

    _configurar_combobox(root, style, fuentes)
    _configurar_botones(style, fuentes)

    style.configure(
        "Ledger.Treeview",
        background=PALETA["folio"],
        fieldbackground=PALETA["folio"],
        foreground=PALETA["tinta"],
        borderwidth=0,
        rowheight=32,
        font=fuentes["cuerpo"],
    )
    style.configure(
        "Ledger.Treeview.Heading",
        background=PALETA["papel"],
        foreground=PALETA["tinta_tenue"],
        borderwidth=0,
        padding=(8, 8),
        font=fuentes["etiqueta_meta"],
    )
    style.map(
        "Ledger.Treeview",
        background=[("selected", PALETA["fila_sel"])],
        foreground=[("selected", PALETA["tinta"])],
    )

    style.configure(
        "Ledger.TNotebook",
        background=PALETA["papel"],
        bordercolor=PALETA["borde_suave"],
        lightcolor=PALETA["papel"],
        darkcolor=PALETA["papel"],
        borderwidth=1,
    )
    style.configure(
        "Ledger.TNotebook.Tab",
        background=PALETA["papel"],
        foreground=PALETA["tinta_sec"],
        focuscolor=PALETA["folio"],
        padding=(16, 8),
        borderwidth=0,
        font=fuentes["cuerpo_bold"],
    )
    style.map(
        "Ledger.TNotebook.Tab",
        background=[("selected", PALETA["folio"])],
        foreground=[("selected", PALETA["acento"])],
    )
    return fuentes
