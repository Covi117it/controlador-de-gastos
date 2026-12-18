from collections.abc import Sequence
from pathlib import Path
from typing import Any

from importers.parser_pdf_popular import leer_comprobante_pdf
from services import gestor_gastos
from services.categorizador import CATEGORIA_DEFECTO, clasificar_categoria

MAX_DETALLES_ERROR = 5


def _indexar_por_nombre(items: list[dict[str, Any]]) -> dict[str, int]:
    return {str(item["nombre"]).strip().lower(): int(item["id"]) for item in items}


def importar_comprobantes_pdf(rutas: Sequence[str | Path]) -> dict[str, Any]:
    """
    Importa uno o varios comprobantes PDF de Banco Popular como transferencias.
    Usa la fecha real del comprobante y evita duplicados por número de referencia.
    """
    if not rutas:
        raise ValueError("Debes seleccionar al menos un archivo PDF.")

    # Precarga única fuera del bucle (evita consultas N+1)
    categorias = gestor_gastos.obtener_categorias()
    metodos = gestor_gastos.obtener_metodos_pago()
    categorias_map = _indexar_por_nombre(categorias)
    metodos_map = _indexar_por_nombre(metodos)

    categoria_otros_id = categorias_map.get(
        CATEGORIA_DEFECTO.lower(), int(categorias[0]["id"])
    )
    metodo_transferencia_id = metodos_map.get(
        "transferencia", int(metodos[0]["id"])
    )

    detalles_error: list[str] = []
    resumen: dict[str, Any] = {
        "revisados": len(rutas),
        "importados": 0,
        "duplicados": 0,
        "errores": 0,
        "detalle_errores": detalles_error,
    }

    for ruta in rutas:
        nombre = Path(ruta).name
        try:
            movimiento = leer_comprobante_pdf(ruta)
        except (ValueError, RuntimeError, OSError) as error:
            resumen["errores"] += 1
            if len(detalles_error) < MAX_DETALLES_ERROR:
                detalles_error.append(f"{nombre}: {error}")
            continue

        nombre_cat = clasificar_categoria(movimiento["descripcion"], tipo="consumo")
        categoria_id = categorias_map.get(nombre_cat.lower(), categoria_otros_id)

        try:
            gestor_gastos.registrar_gasto(
                fecha=movimiento["fecha"],
                monto=movimiento["monto"],
                categoria_id=categoria_id,
                metodo_pago_id=metodo_transferencia_id,
                descripcion=movimiento["descripcion"],
                origen="banco",
                referencia_externa=movimiento["referencia_externa"],
            )
            resumen["importados"] += 1
        except ValueError:
            resumen["duplicados"] += 1

    return resumen
