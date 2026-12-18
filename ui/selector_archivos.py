from pathlib import Path
import shutil
import subprocess
from tkinter import filedialog


def obtener_directorio_descargas() -> Path:
    """Devuelve la carpeta de Descargas del usuario (XDG en Linux con respaldos)."""
    if shutil.which("xdg-user-dir"):
        try:
            res = subprocess.run(
                ["xdg-user-dir", "DOWNLOAD"],
                capture_output=True,
                text=True,
                timeout=3,
                check=False,
            )
            if res.returncode == 0 and res.stdout.strip():
                ruta = Path(res.stdout.strip())
                if ruta.is_dir():
                    return ruta
        except OSError:
            pass

    home = Path.home()
    for nombre in ("Descargas", "Downloads"):
        candidata = home / nombre
        if candidata.is_dir():
            return candidata
    return home


def hay_selector_nativo() -> bool:
    """Indica si existe kdialog o zenity para abrir el selector nativo del sistema."""
    return bool(shutil.which("kdialog") or shutil.which("zenity"))


def _ejecutar_selector(comando: list[str]) -> tuple[str, ...] | None:
    """
    Ejecuta un selector nativo. Devuelve tupla de rutas (vacía si cancela),
    o None si la herramienta falló y conviene probar otro respaldo.
    """
    try:
        res = subprocess.run(comando, capture_output=True, text=True, check=False)
    except OSError:
        return None
    if res.returncode == 0:
        return tuple(linea.strip() for linea in res.stdout.splitlines() if linea.strip())
    if res.returncode == 1:
        return ()
    return None


def seleccionar_pdfs(
    titulo: str = "Seleccionar comprobantes PDF",
    directorio_inicial: Path | None = None,
    usar_tk: bool = True,
) -> tuple[str, ...]:
    """Abre un selector múltiple de PDFs usando kdialog, zenity o tkinter."""
    inicio = directorio_inicial or obtener_directorio_descargas()
    ruta_con_barra = f"{inicio}/"

    if shutil.which("kdialog"):
        resultado = _ejecutar_selector(
            [
                "kdialog",
                "--title",
                titulo,
                "--multiple",
                "--separate-output",
                "--getopenfilename",
                ruta_con_barra,
                "Documentos PDF (*.pdf)",
            ]
        )
        if resultado is not None:
            return resultado

    if shutil.which("zenity"):
        resultado = _ejecutar_selector(
            [
                "zenity",
                "--file-selection",
                "--multiple",
                "--separator=\n",
                f"--title={titulo}",
                f"--filename={ruta_con_barra}",
                "--file-filter=Documentos PDF | *.pdf",
                "--file-filter=Todos los archivos | *",
            ]
        )
        if resultado is not None:
            return resultado

    if not usar_tk:
        return ()

    rutas = filedialog.askopenfilenames(
        title=titulo,
        initialdir=str(inicio),
        filetypes=[("Documentos PDF", "*.pdf"), ("Todos los archivos", "*.*")],
    )
    return tuple(rutas)
