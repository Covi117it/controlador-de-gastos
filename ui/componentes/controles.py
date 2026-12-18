import tkinter as tk

from ui.tokens import PALETA


def crear_input(
    parent: tk.Misc,
    ancho: int,
    fuente: tuple[str, int] | tuple[str, int, str],
) -> tk.Entry:
    """Crea un Entry estilizado sobre fondo 'campo' con borde de foco."""
    return tk.Entry(
        parent,
        width=ancho,
        bg=PALETA["campo"],
        fg=PALETA["tinta"],
        insertbackground=PALETA["tinta"],
        relief="flat",
        highlightthickness=1,
        highlightbackground=PALETA["borde_suave"],
        highlightcolor=PALETA["borde_foco"],
        font=fuente,
    )
