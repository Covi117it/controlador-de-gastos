from typing import Any

from database import repositorio
from services.gestor_gastos import validar_mes


def _mes_anterior(mes: str) -> str:
    """Devuelve el mes calendario anterior en formato YYYY-MM."""
    anio, num_mes = map(int, mes.split("-"))
    if num_mes == 1:
        return f"{anio - 1}-12"
    return f"{anio}-{num_mes - 1:02d}"


def generar_resumen_mensual(mes: str) -> dict[str, Any]:
    """Calcula totales, porcentajes y comparativa contra el mes anterior."""
    mes_valido = validar_mes(mes.strip())

    categorias_raw = repositorio.obtener_resumen_por_categoria(mes_valido)
    metodos_raw = repositorio.obtener_resumen_por_metodo(mes_valido)

    total_gastado = round(sum(float(c["gastado"]) for c in categorias_raw), 2)
    cantidad_movimientos = sum(int(c["cantidad"]) for c in categorias_raw)
    promedio = (
        round(total_gastado / cantidad_movimientos, 2)
        if cantidad_movimientos > 0
        else 0.0
    )

    por_categoria: list[dict[str, Any]] = []
    for cat in categorias_raw:
        gastado = round(float(cat["gastado"]), 2)
        presupuesto = round(float(cat["presupuesto"]), 2)
        porcentaje_total = (
            round((gastado / total_gastado) * 100, 1) if total_gastado > 0 else 0.0
        )
        excedido = presupuesto > 0 and gastado > presupuesto

        por_categoria.append(
            {
                "id": cat["id"],
                "categoria": cat["categoria"],
                "gastado": gastado,
                "cantidad": int(cat["cantidad"]),
                "presupuesto": presupuesto,
                "porcentaje": porcentaje_total,
                "excedido": excedido,
            }
        )

    por_metodo: list[dict[str, Any]] = []
    for met in metodos_raw:
        gastado = round(float(met["gastado"]), 2)
        porcentaje = (
            round((gastado / total_gastado) * 100, 1) if total_gastado > 0 else 0.0
        )
        por_metodo.append(
            {
                "metodo": met["metodo"],
                "gastado": gastado,
                "cantidad": int(met["cantidad"]),
                "porcentaje": porcentaje,
            }
        )

    mes_prev = _mes_anterior(mes_valido)
    total_anterior = round(repositorio.obtener_total_mes(mes_prev), 2)
    diferencia = round(total_gastado - total_anterior, 2)
    variacion_pct = (
        round((diferencia / total_anterior) * 100, 1) if total_anterior > 0 else None
    )

    return {
        "mes": mes_valido,
        "mes_anterior": mes_prev,
        "total_gastado": total_gastado,
        "total_anterior": total_anterior,
        "diferencia": diferencia,
        "variacion_pct": variacion_pct,
        "cantidad_movimientos": cantidad_movimientos,
        "promedio": promedio,
        "por_categoria": por_categoria,
        "por_metodo": por_metodo,
    }


if __name__ == "__main__":
    from datetime import date

    mes_actual = date.today().strftime("%Y-%m")
    resumen = generar_resumen_mensual(mes_actual)
    print(f"Resumen de {resumen['mes']}: {resumen['total_gastado']}")
    print("Por categoría:", resumen["por_categoria"])
    print("Por método:", resumen["por_metodo"])