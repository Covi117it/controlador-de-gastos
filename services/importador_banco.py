from database import repositorio
from importers.imap_cliente import obtener_correos_banco
from importers.parser_popular import parsear_notificacion_popular
from services import gestor_gastos
from services.categorizador import CATEGORIA_DEFECTO, clasificar_categoria


def _indexar_por_nombre(items: list[dict]) -> dict[str, int]:
    """Construye un mapa nombre-normalizado -> id para búsquedas O(1)."""
    return {str(item["nombre"]).strip().lower(): int(item["id"]) for item in items}


def _resolver_id(mapa: dict[str, int], nombre: str, respaldo_id: int) -> int:
    return mapa.get(nombre.strip().lower(), respaldo_id)


def sincronizar_banco_popular(dias: int = 30) -> dict[str, int]:
    """
    Lee correos de Banco Popular y registra los consumos y retiros aprobados no duplicados.
    Devuelve contadores: revisados, importados, duplicados, ignorados.
    """
    if dias < 1 or dias > 365:
        raise ValueError("El rango de días debe estar entre 1 y 365.")

    correos = obtener_correos_banco(dias=dias)

    # Precarga única fuera del bucle (evita consultas repetitivas N+1)
    categorias = gestor_gastos.obtener_categorias()
    metodos = gestor_gastos.obtener_metodos_pago()
    categorias_map = _indexar_por_nombre(categorias)
    metodos_map = _indexar_por_nombre(metodos)

    categoria_otros_id = _resolver_id(
        categorias_map, CATEGORIA_DEFECTO, int(categorias[0]["id"])
    )
    metodo_debito_id = _resolver_id(
        metodos_map, "Tarjeta de Débito", int(metodos[0]["id"])
    )
    metodo_efectivo_id = _resolver_id(metodos_map, "Efectivo", metodo_debito_id)

    resumen = {
        "revisados": len(correos),
        "importados": 0,
        "duplicados": 0,
        "ignorados": 0,
    }

    for correo in correos:
        movimiento = parsear_notificacion_popular(correo["html"])
        if movimiento is None:
            resumen["ignorados"] += 1
            continue

        tipo = str(movimiento.get("tipo", "consumo")).strip().lower()
        nombre_categoria = clasificar_categoria(movimiento["descripcion"], tipo=tipo)
        categoria_id = _resolver_id(categorias_map, nombre_categoria, categoria_otros_id)
        metodo_id = metodo_efectivo_id if tipo == "retiro" else metodo_debito_id

        try:
            gestor_gastos.registrar_gasto(
                fecha=movimiento["fecha"],
                monto=movimiento["monto"],
                categoria_id=categoria_id,
                metodo_pago_id=metodo_id,
                descripcion=movimiento["descripcion"],
                origen="banco",
                referencia_externa=correo["message_id"],
            )
            resumen["importados"] += 1
        except ValueError:
            resumen["duplicados"] += 1

    return resumen


def recategorizar_gastos_banco() -> dict[str, int]:
    """
    Aplica las reglas de categorización actual a los gastos importados del banco
    sin sobrescribir registros manuales. Ejecuta una sola transacción en lote.
    """
    categorias = gestor_gastos.obtener_categorias()
    categorias_map = _indexar_por_nombre(categorias)
    categoria_otros_id = _resolver_id(
        categorias_map, CATEGORIA_DEFECTO, int(categorias[0]["id"])
    )

    gastos = gestor_gastos.obtener_gastos()
    actualizaciones: list[tuple[int, int]] = []
    evaluados = 0

    for gasto in gastos:
        if gasto["origen"] != "banco":
            continue
        evaluados += 1
        descripcion = str(gasto["descripcion"] or "")
        tipo = "retiro" if descripcion.lower().startswith("retiro atm") else "consumo"
        objetivo = clasificar_categoria(descripcion, tipo=tipo)
        if objetivo.lower() == str(gasto["categoria"]).strip().lower():
            continue
        nuevo_id = _resolver_id(categorias_map, objetivo, categoria_otros_id)
        actualizaciones.append((nuevo_id, int(gasto["id"])))

    actualizados = repositorio.actualizar_categorias_en_lote(actualizaciones)
    return {"evaluados": evaluados, "actualizados": actualizados}
