from datetime import date, timedelta
import email
from email.message import Message
import imaplib
import os

from dotenv import load_dotenv

MESES_IMAP = (
    "", "Jan", "Feb", "Mar", "Apr", "May", "Jun",
    "Jul", "Aug", "Sep", "Oct", "Nov", "Dec",
)


def _fecha_imap(dias_atras: int) -> str:
    """Formatea la fecha en inglés (ej. '17-Nov-2026'), obligatorio en IMAP."""
    objetivo = date.today() - timedelta(days=dias_atras)
    return f"{objetivo.day:02d}-{MESES_IMAP[objetivo.month]}-{objetivo.year}"


def _decodificar_bytes(payload: bytes, charset: str | None) -> str:
    """Decodifica bytes probando el charset declarado, UTF-8 y Windows-1252/Latin-1."""
    candidatos: list[str] = []
    vistos: set[str] = set()
    for codificacion in (charset, "utf-8", "windows-1252", "latin-1"):
        if codificacion and codificacion.lower() not in vistos:
            candidatos.append(codificacion)
            vistos.add(codificacion.lower())

    for codificacion in candidatos:
        try:
            return payload.decode(codificacion)
        except (LookupError, UnicodeDecodeError):
            continue
    return payload.decode("utf-8", errors="replace")


def _extraer_html(mensaje: Message) -> str:
    """Obtiene el cuerpo HTML decodificado de un correo."""
    if mensaje.is_multipart():
        for parte in mensaje.walk():
            if parte.get_content_type() == "text/html":
                payload = parte.get_payload(decode=True)
                if isinstance(payload, bytes):
                    return _decodificar_bytes(payload, parte.get_content_charset())
    else:
        payload = mensaje.get_payload(decode=True)
        if isinstance(payload, bytes):
            return _decodificar_bytes(payload, mensaje.get_content_charset())
    return ""


def obtener_correos_banco(dias: int = 30) -> list[dict[str, str]]:
    """
    Descarga los correos del remitente configurado en los últimos 'dias'.
    Filtra en el servidor IMAP para evitar escaneos completos.
    """
    load_dotenv()
    host = os.getenv("IMAP_HOST", "imap.gmail.com").strip()
    usuario = os.getenv("IMAP_USER", "").strip()
    clave = os.getenv("IMAP_PASSWORD", "").strip()
    remitente = os.getenv("BANCO_REMITENTE", "notificaciones@popularenlinea.com").strip()

    if not usuario or not clave:
        raise ValueError(
            "Faltan IMAP_USER o IMAP_PASSWORD en el archivo .env."
        )

    conexion = imaplib.IMAP4_SSL(host, 993)
    correos: list[dict[str, str]] = []
    try:
        conexion.login(usuario, clave)
        conexion.select("INBOX", readonly=True)

        criterio = f'(FROM "{remitente}" SINCE "{_fecha_imap(dias)}")'
        estado, datos = conexion.search(None, criterio)
        if estado != "OK" or not datos or not datos[0]:
            return correos

        for uid in datos[0].split():
            estado_msg, partes = conexion.fetch(uid, "(RFC822)")
            if estado_msg != "OK" or not partes:
                continue
            crudo = partes[0]
            if not isinstance(crudo, tuple):
                continue

            mensaje = email.message_from_bytes(crudo[1])
            message_id = (mensaje.get("Message-ID") or "").strip()
            html = _extraer_html(mensaje)
            if message_id and html:
                correos.append({"message_id": message_id, "html": html})
    finally:
        try:
            conexion.logout()
        except imaplib.IMAP4.error:
            pass

    return correos