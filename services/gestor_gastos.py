from datetime import datetime
import math
import sqlite3
from typing import Any

from config import GASTOS_POR_PAGINA_DEFECTO, MAX_GASTOS_POR_PAGINA
from database import repositorio
from models.gasto import Gasto

ORIGENES_VALIDOS = ("manual", "banco")


def validar_fecha(fecha: str) -> str:
    """Verifica que la fecha tenga formato YYYY-MM-DD."""
    try:
        datetime.strptime(fecha, "%Y-%m-%d")
    except ValueError as error:
        raise ValueError(
            "La fecha debe tener el formato YYYY-MM-DD (ej. 2026-12-16)."
        ) from error
    return fecha


def validar_mes(mes: str) -> str:
    """Verifica que el mes tenga formato YYYY-MM."""
    try:
        datetime.strptime(mes, "%Y-%m")
    except ValueError as error:
        raise ValueError(
            "El mes debe tener el formato YYYY-MM (ej. 2026-12)."
        ) from error
    return mes


def _parsear_monto(monto: float | int | str) -> float:
    """Convierte y valida un monto finito mayor que cero."""
    texto = monto.strip().replace(",", ".") if isinstance(monto, str) else monto
    try:
        valor = float(texto)
    except (TypeError, ValueError) as error:
        raise ValueError("El monto debe ser un número válido.") from error

    if not math.isfinite(valor):
        raise ValueError("El monto debe ser un número finito válido.")

    valor_redondeado = round(valor, 2)
    if valor_redondeado <= 0:
        raise ValueError("El monto debe ser mayor que 0.")
    return valor_redondeado


def registrar_gasto(
    fecha: str,
    monto: float | int | str,
    categoria_id: int,
    metodo_pago_id: int,
    descripcion: str = "",
    origen: str = "manual",
    referencia_externa: str | None = None,
) -> int:
    """Valida los datos y guarda un nuevo gasto. Devuelve su ID."""
    fecha_valida = validar_fecha(fecha.strip())
    monto_valido = _parsear_monto(monto)

    origen_limpio = origen.strip().lower()
    if origen_limpio not in ORIGENES_VALIDOS:
        raise ValueError("El origen del gasto no es válido.")

    gasto = Gasto(
        fecha=fecha_valida,
        monto=monto_valido,
        categoria_id=categoria_id,
        metodo_pago_id=metodo_pago_id,
        descripcion=descripcion.strip(),
        origen=origen_limpio,
        referencia_externa=referencia_externa,
    )

    try:
        return repositorio.insertar_gasto(gasto)
    except sqlite3.IntegrityError as error:
        raise ValueError(
            "No se pudo guardar el gasto (categoría/método inválido o gasto duplicado)."
        ) from error


def _validar_id_opcional(valor: int | None, etiqueta: str) -> int | None:
    if valor is None:
        return None
    if valor <= 0:
        raise ValueError(f"El ID de {etiqueta} debe ser un número positivo.")
    return valor


def obtener_gastos(
    mes: str | None = None,
    categoria_id: int | None = None,
    metodo_pago_id: int | None = None,
) -> list[dict[str, Any]]:
    """Devuelve la lista de gastos filtrada opcionalmente por mes, categoría y método."""
    if mes:
        mes = validar_mes(mes.strip())
    cat_id = _validar_id_opcional(categoria_id, "categoría")
    met_id = _validar_id_opcional(metodo_pago_id, "método de pago")
    return repositorio.listar_gastos(
        mes=mes, categoria_id=cat_id, metodo_pago_id=met_id
    )


def _validar_entero_rango(
    valor: int, etiqueta: str, minimo: int, maximo: int | None = None
) -> int:
    """Valida que un parámetro sea un entero (no booleano) dentro del rango."""
    if isinstance(valor, bool) or not isinstance(valor, int):
        raise ValueError(f"{etiqueta} debe ser un número entero.")
    if valor < minimo:
        raise ValueError(f"{etiqueta} debe ser al menos {minimo}.")
    if maximo is not None and valor > maximo:
        raise ValueError(f"{etiqueta} no puede superar {maximo}.")
    return valor


def obtener_gastos_con_total(
    mes: str | None = None,
    categoria_id: int | None = None,
    metodo_pago_id: int | None = None,
    pagina: int | None = None,
    por_pagina: int | None = None,
) -> dict[str, Any]:
    """
    Devuelve los gastos filtrados junto con su cantidad y total calculado en BD.
    Si se indica `pagina` o `por_pagina`, aplica paginación en SQLite.
    """
    mes_valido = validar_mes(mes.strip()) if mes else None
    cat_id = _validar_id_opcional(categoria_id, "categoría")
    met_id = _validar_id_opcional(metodo_pago_id, "método de pago")

    resumen = repositorio.resumir_gastos(
        mes=mes_valido, categoria_id=cat_id, metodo_pago_id=met_id
    )
    cantidad = int(resumen["cantidad"])
    total = float(resumen["total"])

    if pagina is None and por_pagina is None:
        gastos = repositorio.listar_gastos(
            mes=mes_valido, categoria_id=cat_id, metodo_pago_id=met_id
        )
        return {
            "gastos": gastos,
            "cantidad": cantidad,
            "total": total,
            "pagina": 1,
            "por_pagina": cantidad,
            "total_paginas": 1,
        }

    pagina_pedida = _validar_entero_rango(
        1 if pagina is None else pagina, "La página", minimo=1
    )
    limite = _validar_entero_rango(
        GASTOS_POR_PAGINA_DEFECTO if por_pagina is None else por_pagina,
        "El tamaño de página",
        minimo=1,
        maximo=MAX_GASTOS_POR_PAGINA,
    )
    total_paginas = max(1, math.ceil(cantidad / limite))
    pagina_actual = min(pagina_pedida, total_paginas)
    desplazamiento = (pagina_actual - 1) * limite

    gastos = repositorio.listar_gastos(
        mes=mes_valido,
        categoria_id=cat_id,
        metodo_pago_id=met_id,
        limite=limite,
        desplazamiento=desplazamiento,
    )
    return {
        "gastos": gastos,
        "cantidad": cantidad,
        "total": total,
        "pagina": pagina_actual,
        "por_pagina": limite,
        "total_paginas": total_paginas,
    }


def cambiar_categoria_gasto(gasto_id: int, categoria_id: int) -> bool:
    """Valida los IDs y actualiza la categoría de un gasto existente."""
    if gasto_id <= 0:
        raise ValueError("El ID del gasto debe ser un número positivo.")
    if categoria_id <= 0:
        raise ValueError("El ID de categoría debe ser un número positivo.")
    try:
        return repositorio.actualizar_categoria_gasto(gasto_id, categoria_id)
    except sqlite3.IntegrityError as error:
        raise ValueError("La categoría seleccionada no existe.") from error


def borrar_gasto(gasto_id: int) -> bool:
    """Elimina un gasto por su ID."""
    if gasto_id <= 0:
        raise ValueError("El ID del gasto debe ser un número positivo.")
    return repositorio.eliminar_gasto(gasto_id)


def obtener_categorias() -> list[dict[str, Any]]:
    """Devuelve las categorías disponibles."""
    return repositorio.obtener_categorias()


def obtener_metodos_pago() -> list[dict[str, Any]]:
    """Devuelve los métodos de pago disponibles."""
    return repositorio.obtener_metodos_pago()
