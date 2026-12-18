MESES_ES = (
    "",
    "Enero",
    "Febrero",
    "Marzo",
    "Abril",
    "Mayo",
    "Junio",
    "Julio",
    "Agosto",
    "Septiembre",
    "Octubre",
    "Noviembre",
    "Diciembre",
)

DIAS_ES = ("L", "M", "X", "J", "V", "S", "D")


def desplazar_mes(anio: int, mes: int, delta: int) -> tuple[int, int]:
    """Suma o resta 'delta' meses devolviendo la nueva tupla (anio, mes)."""
    total = (anio * 12 + (mes - 1)) + delta
    return divmod(total, 12)[0], (total % 12) + 1
