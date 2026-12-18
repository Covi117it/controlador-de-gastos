from datetime import datetime
from html.parser import HTMLParser
import re
from typing import Any
import unicodedata


class _ExtractorTablas(HTMLParser):
    """Extrae filas y celdas de texto limpio desde un correo HTML."""

    def __init__(self) -> None:
        super().__init__()
        self.filas: list[list[str]] = []
        self._fila_actual: list[str] | None = None
        self._celda_actual: list[str] | None = None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag == "tr":
            self._fila_actual = []
        elif tag in ("td", "th") and self._fila_actual is not None:
            self._celda_actual = []

    def handle_data(self, data: str) -> None:
        if self._celda_actual is not None:
            self._celda_actual.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag in ("td", "th") and self._celda_actual is not None and self._fila_actual is not None:
            texto = " ".join("".join(self._celda_actual).split())
            self._fila_actual.append(texto)
            self._celda_actual = None
        elif tag == "tr" and self._fila_actual is not None:
            if any(self._fila_actual):
                self.filas.append(self._fila_actual)
            self._fila_actual = None


def _limpiar_monto(texto: str) -> str | None:
    """Extrae el número limpio desde textos como 'RD$1,250.50'."""
    coincidencia = re.search(r"[\d,]+(?:\.\d{1,2})?", texto)
    if not coincidencia:
        return None
    return coincidencia.group(0).replace(",", "")


def _convertir_fecha(texto: str) -> str | None:
    """Convierte 'DD/MM/YYYY' a 'YYYY-MM-DD'."""
    try:
        return datetime.strptime(texto.strip(), "%d/%m/%Y").strftime("%Y-%m-%d")
    except ValueError:
        return None


def _normalizar_encabezado(texto: str) -> str:
    """Pasa un encabezado de tabla a minúsculas y sin acentos."""
    sin_acentos = "".join(
        caracter
        for caracter in unicodedata.normalize("NFKD", texto)
        if not unicodedata.combining(caracter)
    )
    return " ".join(sin_acentos.lower().split())


def _detectar_tipo(encabezados: list[str]) -> str | None:
    """Identifica si la tabla corresponde a un consumo o a un retiro de ATM."""
    conjunto = set(encabezados)
    if {"monto", "fecha", "comercio", "estatus"}.issubset(conjunto):
        return "consumo"
    if {"monto", "fecha", "cajero automatico", "estatus"}.issubset(conjunto):
        return "retiro"
    return None


def parsear_notificacion_popular(html: str) -> dict[str, Any] | None:
    """
    Extrae un consumo o retiro aprobado desde el HTML de Banco Popular.
    Devuelve None si el correo no corresponde o la transacción no fue aprobada.
    """
    parser = _ExtractorTablas()
    parser.feed(html)

    for indice, fila in enumerate(parser.filas[:-1]):
        encabezados = [_normalizar_encabezado(celda) for celda in fila]
        tipo = _detectar_tipo(encabezados)
        if tipo is None:
            continue

        valores = parser.filas[indice + 1]
        if len(valores) < len(encabezados):
            continue

        datos = dict(zip(encabezados, valores))
        if datos.get("estatus", "").strip().lower() not in ("aprobada", "aprobado"):
            return None

        monto = _limpiar_monto(datos.get("monto", ""))
        fecha = _convertir_fecha(datos.get("fecha", ""))
        moneda = datos.get("moneda", "").strip()

        if not monto or not fecha:
            return None

        if tipo == "retiro":
            cajero = datos.get("cajero automatico", "").strip()
            descripcion = f"Retiro ATM - {cajero}" if cajero else "Retiro ATM Banco Popular"
        else:
            comercio = datos.get("comercio", "").strip()
            descripcion = comercio or "Consumo Banco Popular"

        if moneda and "peso" not in moneda.lower():
            descripcion = f"{descripcion} ({moneda})"

        return {
            "fecha": fecha,
            "monto": monto,
            "descripcion": descripcion,
            "tipo": tipo,
        }

    return None