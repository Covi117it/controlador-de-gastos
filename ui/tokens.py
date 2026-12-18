from tkinter import font as tkfont

Fuentes = dict[str, tuple[str, int] | tuple[str, int, str]]

PALETA: dict[str, str] = {
    "papel": "#F6F4EF",          # Lienzo principal
    "folio": "#FDFCF9",          # Tarjetas y paneles elevados
    "campo": "#EFECE4",          # Inputs (ligeramente más oscuros)
    "fila_par": "#F8F6F0",       # Cebreado sutil en la tabla
    "fila_sel": "#E3ECE8",       # Fila seleccionada (tinte del acento)
    "borde_suave": "#E3DEC9",    # Separadores y contornos de 1px
    "borde_foco": "#2E5E4E",     # Borde activo al enfocar un campo
    "tinta": "#1C1B18",          # Texto principal y cifras
    "tinta_sec": "#57534E",      # Etiquetas de apoyo
    "tinta_tenue": "#8C857B",    # Metadatos y encabezados pequeños
    "acento": "#2E5E4E",         # Verde contable (acción principal)
    "acento_hover": "#234A3D",
    "peligro": "#B44332",        # Terracota (eliminar / error)
    "peligro_hover": "#923426",
    "deshabilitado_bg": "#E8E4DA",
    "deshabilitado_fg": "#A8A29E",
    "blanco": "#FDFCF9",
}

# Escala de espaciado (múltiplos de 4/8px)
ESPACIADO: dict[str, int] = {
    "xs": 4,
    "sm": 8,
    "md": 16,
    "lg": 24,
}


def _elegir_fuente(candidatas: tuple[str, ...], respaldo: str) -> str:
    """Devuelve la primera fuente instalada en el sistema."""
    disponibles = set(tkfont.families())
    for nombre in candidatas:
        if nombre in disponibles:
            return nombre
    return respaldo


def obtener_fuentes() -> Fuentes:
    """Define la escala tipográfica (sans para interfaz, mono para cifras)."""
    sans = _elegir_fuente(
        ("Inter", "Noto Sans", "Cantarell", "DejaVu Sans"), "TkDefaultFont"
    )
    mono = _elegir_fuente(
        ("JetBrains Mono", "DejaVu Sans Mono", "Liberation Mono"), "TkFixedFont"
    )
    return {
        "etiqueta_meta": (sans, 8, "bold"),
        "etiqueta": (sans, 9),
        "cuerpo": (sans, 10),
        "cuerpo_bold": (sans, 10, "bold"),
        "titulo_seccion": (sans, 12, "bold"),
        "monto_input": (mono, 13, "bold"),
        "cifra_tabla": (mono, 10),
        "cifra_hero": (mono, 20, "bold"),
    }
