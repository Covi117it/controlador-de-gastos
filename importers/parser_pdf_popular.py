from datetime import datetime
from functools import lru_cache
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
from typing import Any

MAX_PDF_BYTES = 15 * 1024 * 1024
PDF_MAGIC = b"%PDF-"
MIN_TEXTO_DIRECTO = 20
TIMEOUT_SEGUNDOS = 25

_RE_FECHA = re.compile(r"\b(\d{2}/\d{2}/\d{4})\b")
_RE_MONTO = re.compile(r"\b(RD|US)\s*[$S]\s*([\d,]+(?:\.\d{1,2})?)", re.IGNORECASE)
_RE_IMPUESTO = re.compile(
    r"impuesto\s+dgii[^:\n]*:\s*(?:(?:RD|US)\s*[$S]\s*)?([\d,]+(?:\.\d{1,2})?)",
    re.IGNORECASE,
)
_RE_REFERENCIA = re.compile(
    r"no\.?\s*de\s*referencia\s*:\s*([A-Za-z0-9-]+)", re.IGNORECASE
)
_RE_DESCRIPCION = re.compile(
    r"descripci[oó]n\s*:\s*(.+)", re.IGNORECASE
)
_RE_CORTE_COLUMNA = re.compile(
    r"\b(?:impuesto\s+dgii|tasa\s+de\s+cambio|no\.?\s*de\s*referencia)\b.*",
    re.IGNORECASE,
)


def _validar_archivo_pdf(ruta: Path) -> None:
    """Verifica existencia, extensión, tamaño y cabecera binaria %PDF-."""
    if not ruta.is_file():
        raise ValueError(f"No se encontró el archivo '{ruta.name}'.")
    if ruta.suffix.lower() != ".pdf":
        raise ValueError(f"'{ruta.name}' no es un archivo PDF.")
    tamano = ruta.stat().st_size
    if tamano <= 0 or tamano > MAX_PDF_BYTES:
        raise ValueError(f"'{ruta.name}' está vacío o supera el límite de 15 MB.")
    with ruta.open("rb") as archivo:
        cabecera = archivo.read(len(PDF_MAGIC))
    if cabecera != PDF_MAGIC:
        raise ValueError(f"'{ruta.name}' no tiene una cabecera PDF válida.")


@lru_cache(maxsize=1)
def _idioma_tesseract() -> str:
    """Usa español + inglés si spa está instalado; si no, respalda con inglés."""
    try:
        res = subprocess.run(
            ["tesseract", "--list-langs"],
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
        idiomas = {linea.strip().lower() for linea in res.stdout.splitlines()}
        if "spa" in idiomas:
            return "spa+eng"
    except OSError:
        pass
    return "eng"


def _extraer_texto_directo(ruta: Path) -> str:
    if not shutil.which("pdftotext"):
        return ""
    res = subprocess.run(
        ["pdftotext", "-layout", str(ruta), "-"],
        capture_output=True,
        text=True,
        timeout=TIMEOUT_SEGUNDOS,
        check=False,
    )
    return res.stdout.strip() if res.returncode == 0 else ""


def _extraer_texto_ocr(ruta: Path) -> str:
    if not shutil.which("pdftoppm") or not shutil.which("tesseract"):
        raise RuntimeError(
            "Este comprobante es una imagen y requiere 'pdftoppm' y 'tesseract' instalados."
        )
    idioma = _idioma_tesseract()
    with tempfile.TemporaryDirectory() as tmp_dir:
        prefijo = str(Path(tmp_dir) / "pagina")
        conv = subprocess.run(
            ["pdftoppm", "-png", "-r", "150", "-f", "1", "-l", "2", str(ruta), prefijo],
            capture_output=True,
            text=True,
            timeout=TIMEOUT_SEGUNDOS,
            check=False,
        )
        if conv.returncode != 0:
            raise ValueError(f"No se pudo renderizar '{ruta.name}' para OCR.")

        imagenes = sorted(Path(tmp_dir).glob("pagina-*.png"))
        partes: list[str] = []
        for imagen in imagenes:
            ocr = subprocess.run(
                ["tesseract", str(imagen), "stdout", "-l", idioma],
                capture_output=True,
                text=True,
                timeout=TIMEOUT_SEGUNDOS,
                check=False,
            )
            if ocr.returncode == 0 and ocr.stdout.strip():
                partes.append(ocr.stdout.strip())
        return "\n".join(partes)


def extraer_texto_pdf(ruta: Path) -> str:
    """Extrae texto incrustado y, si el PDF es una imagen, aplica OCR."""
    texto = _extraer_texto_directo(ruta)
    if len(texto) >= MIN_TEXTO_DIRECTO:
        return texto
    return _extraer_texto_ocr(ruta)


def _extraer_beneficiario(texto: str) -> str:
    for linea in texto.splitlines():
        coincidencia = _RE_MONTO.search(linea)
        if coincidencia:
            posterior = linea[coincidencia.end() :].strip(" -:|")
            if posterior:
                return " ".join(posterior.split())

    desc = _RE_DESCRIPCION.search(texto)
    if desc:
        limpia = _RE_CORTE_COLUMNA.sub("", desc.group(1)).strip(" -:|")
        if limpia:
            return " ".join(limpia.split())

    return ""


def parsear_comprobante_popular(texto: str) -> dict[str, Any]:
    """
    Extrae fecha, monto (incluyendo impuesto DGII si aplica), descripción
    y referencia única desde el texto de un comprobante de transferencia Popular.
    """
    if not texto or not texto.strip():
        raise ValueError("No se pudo leer texto del comprobante.")

    m_fecha = _RE_FECHA.search(texto)
    if not m_fecha:
        raise ValueError("No se encontró la fecha en el comprobante.")
    try:
        fecha = datetime.strptime(m_fecha.group(1), "%d/%m/%Y").strftime("%Y-%m-%d")
    except ValueError as error:
        raise ValueError("La fecha del comprobante no es válida.") from error

    m_monto = _RE_MONTO.search(texto)
    if not m_monto:
        raise ValueError("No se encontró el monto en el comprobante.")
    moneda = m_monto.group(1).upper()
    monto_base = float(m_monto.group(2).replace(",", ""))

    impuesto = 0.0
    m_impuesto = _RE_IMPUESTO.search(texto)
    if m_impuesto and moneda == "RD":
        impuesto = round(float(m_impuesto.group(1).replace(",", "")), 2)

    monto_total = round(monto_base + impuesto, 2)
    if monto_total <= 0:
        raise ValueError("El monto del comprobante debe ser mayor que 0.")

    m_ref = _RE_REFERENCIA.search(texto)
    if not m_ref:
        raise ValueError("No se encontró el número de referencia en el comprobante.")
    referencia = m_ref.group(1).strip()

    beneficiario = _extraer_beneficiario(texto)
    descripcion = (
        f"Transferencia - {beneficiario}"
        if beneficiario
        else "Transferencia Banco Popular"
    )
    if impuesto > 0:
        descripcion = f"{descripcion} (incl. DGII {impuesto:.2f})"
    if moneda != "RD":
        descripcion = f"{descripcion} ({moneda}D)"

    return {
        "fecha": fecha,
        "monto": f"{monto_total:.2f}",
        "descripcion": descripcion,
        "referencia_externa": f"pdf-popular-{referencia}",
        "impuesto": impuesto,
    }


def leer_comprobante_pdf(ruta: str | Path) -> dict[str, Any]:
    """Valida, extrae texto y parsea un comprobante PDF de Banco Popular."""
    archivo = Path(ruta)
    _validar_archivo_pdf(archivo)
    texto = extraer_texto_pdf(archivo)
    return parsear_comprobante_popular(texto)
