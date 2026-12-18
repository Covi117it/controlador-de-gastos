from database.conexion import obtener_conexion
from models.gasto import Gasto

def obtener_categorias() -> list[dict]:
    """Devuelve todas las categorías ordenadas por nombre."""
    conexion = obtener_conexion()
    try:
        filas = conexion.execute(
            "SELECT id, nombre, presupuesto_mensual FROM categorias ORDER BY nombre;"
        ).fetchall()
        return [dict(fila) for fila in filas]
    finally:
        conexion.close()

def obtener_metodos_pago() -> list[dict]:
    conexion = obtener_conexion()
    try:
        filas = conexion.execute(
            "SELECT id, nombre FROM metodos_pago ORDER BY nombre;"
        ).fetchall()
        return [dict(fila) for fila in filas]
    finally:
        conexion.close()

def insertar_gasto(gasto: Gasto) -> int:
    """Guarda un gasto en la BD y devuelve su nuevo ID."""
    conexion = obtener_conexion()
    try:
        with conexion:
            cursor = conexion.execute(
                """
                INSERT INTO gastos (
                    fecha, monto, descripcion, categoria_id,
                    metodo_pago_id, origen, referencia_externa
                )
                VALUES (?, ?, ?, ?, ?, ?, ?);
                """,
                (
                    gasto.fecha,
                    gasto.monto,
                    gasto.descripcion,
                    gasto.categoria_id,
                    gasto.metodo_pago_id,
                    gasto.origen,
                    gasto.referencia_externa,
                ),
            )
            return cursor.lastrowid # type: ignore
    finally:
        conexion.close()

def _construir_where_gastos(
    mes: str | None = None,
    categoria_id: int | None = None,
    metodo_pago_id: int | None = None,
) -> tuple[str, list[object]]:
    """Construye la cláusula WHERE y parámetros reutilizables para filtros de gastos."""
    condiciones: list[str] = []
    parametros: list[object] = []
    if mes:
        condiciones.append("g.fecha >= ? AND g.fecha <= ?")
        parametros.extend((f"{mes}-01", f"{mes}-31"))
    if categoria_id is not None:
        condiciones.append("g.categoria_id = ?")
        parametros.append(categoria_id)
    if metodo_pago_id is not None:
        condiciones.append("g.metodo_pago_id = ?")
        parametros.append(metodo_pago_id)
    clausula = f" WHERE {' AND '.join(condiciones)}" if condiciones else ""
    return clausula, parametros


def resumir_gastos(
    mes: str | None = None,
    categoria_id: int | None = None,
    metodo_pago_id: int | None = None,
) -> dict[str, int | float]:
    """Calcula la cantidad total y la suma de montos filtrados directamente en SQLite."""
    clausula, parametros = _construir_where_gastos(mes, categoria_id, metodo_pago_id)
    conexion = obtener_conexion()
    try:
        fila = conexion.execute(
            f"""
            SELECT
                COUNT(g.id) AS cantidad,
                COALESCE(SUM(g.monto), 0) AS total
            FROM gastos g
            {clausula};
            """,
            tuple(parametros),
        ).fetchone()
        return {
            "cantidad": int(fila["cantidad"]) if fila else 0,
            "total": round(float(fila["total"]), 2) if fila else 0.0,
        }
    finally:
        conexion.close()


def listar_gastos(
    mes: str | None = None,
    categoria_id: int | None = None,
    metodo_pago_id: int | None = None,
    limite: int | None = None,
    desplazamiento: int = 0,
) -> list[dict]:
    """
    Devuelve los gastos con el nombre de su categoría y método de pago.
    Permite filtrar por mes ('YYYY-MM'), categoría, método y paginar con LIMIT/OFFSET.
    """
    clausula, parametros = _construir_where_gastos(mes, categoria_id, metodo_pago_id)
    consulta = f"""
        SELECT
            g.id,
            g.fecha,
            g.monto,
            g.descripcion,
            g.origen,
            c.nombre AS categoria,
            m.nombre AS metodo_pago
        FROM gastos g
        JOIN categorias c ON g.categoria_id = c.id
        JOIN metodos_pago m ON g.metodo_pago_id = m.id
        {clausula}
        ORDER BY g.id ASC
    """
    if limite is not None:
        consulta += " LIMIT ? OFFSET ?"
        parametros.extend((limite, desplazamiento))
    consulta += ";"

    conexion = obtener_conexion()
    try:
        filas = conexion.execute(consulta, tuple(parametros)).fetchall()
        return [dict(fila) for fila in filas]
    finally:
        conexion.close()

def eliminar_gasto(gasto_id: int) -> bool:
    """Elimina un gasto por ID. Devuelve True si existía y fue borrado."""
    conexion = obtener_conexion()
    try:
        with conexion:
            cursor = conexion.execute(
                "DELETE FROM gastos WHERE id = ?;",
                (gasto_id,),
            )
            return cursor.rowcount > 0
    finally:
        conexion.close()

def obtener_resumen_por_categoria(mes: str) -> list[dict]:
    """Suma gastos y cantidad de movimientos por categoría para un mes (YYYY-MM)."""
    conexion = obtener_conexion()
    try:
        filas = conexion.execute(
            """
            SELECT
                c.id,
                c.nombre AS categoria,
                c.presupuesto_mensual AS presupuesto,
                COALESCE(SUM(g.monto), 0) AS gastado,
                COUNT(g.id) AS cantidad
            FROM categorias c
            LEFT JOIN gastos g
                ON g.categoria_id = c.id
                AND strftime('%Y-%m', g.fecha) = ?
            GROUP BY c.id, c.nombre, c.presupuesto_mensual
            ORDER BY gastado DESC, c.nombre ASC;
            """,
            (mes, ),
        ).fetchall()
        return [dict(fila) for fila in filas]
    finally:
        conexion.close()

def obtener_resumen_por_metodo(mes: str) -> list[dict]:
    """Suma gastos por método de pago para un mes (YYYY-MM)."""
    conexion = obtener_conexion()
    try:
        filas = conexion.execute(
            """
            SELECT
                m.nombre AS metodo,
                COALESCE(SUM(g.monto), 0) AS gastado,
                COUNT(g.id) AS cantidad
            FROM metodos_pago m
            LEFT JOIN gastos g
                ON g.metodo_pago_id = m.id
                AND strftime('%Y-%m', g.fecha) = ?
            GROUP BY m.id, m.nombre
            ORDER BY gastado DESC, m.nombre ASC;
            """,
            (mes,),
        ).fetchall()
        return [dict(fila) for fila in filas]
    finally:
        conexion.close()

def actualizar_categoria_gasto(gasto_id: int, categoria_id: int) -> bool:
    """Actualiza la categoría de un gasto por ID. Devuelve True si existía."""
    conexion = obtener_conexion()
    try:
        with conexion:
            cursor = conexion.execute(
                "UPDATE gastos SET categoria_id = ? WHERE id = ?;",
                (categoria_id, gasto_id),
            )
            return cursor.rowcount > 0
    finally:
        conexion.close()


def actualizar_categorias_en_lote(actualizaciones: list[tuple[int, int]]) -> int:
    """Actualiza la categoría de varios gastos en una sola transacción: [(categoria_id, gasto_id)]."""
    if not actualizaciones:
        return 0
    conexion = obtener_conexion()
    try:
        with conexion:
            cursor = conexion.executemany(
                "UPDATE gastos SET categoria_id = ? WHERE id = ?;",
                actualizaciones,
            )
            return cursor.rowcount if cursor.rowcount and cursor.rowcount > 0 else len(actualizaciones)
    finally:
        conexion.close()


def obtener_total_mes(mes: str) -> float:
     """Devuelve el total gastado en un mes (YYYY-MM)."""
     conexion = obtener_conexion()
     try:
         fila = conexion.execute(
              """
            SELECT COALESCE(SUM(monto), 0) AS total
            FROM gastos
            WHERE strftime('%Y-%m', fecha) = ?;
            """,
            (mes,),
         ).fetchone()
         return float(fila["total"]) if fila else 0.0
     finally:
         conexion.close()