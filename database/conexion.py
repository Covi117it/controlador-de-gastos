import sqlite3
from config import (
    CATEGORIAS_INICIALES,
    DATA_DIR,
    DB_PATH,
    METODOS_PAGO_INICIALES
)

def obtener_conexion() -> sqlite3.Connection:
    """Abre y configura una conexión a la base de datos SQLite."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    conexion = sqlite3.connect(DB_PATH)
    conexion.row_factory = sqlite3.Row
    conexion.execute("PRAGMA foreign_keys = ON;")

    return conexion

def inicializar_db() -> None:
    """Crea las tablas y carga las categorías y métodos de pago iniciales."""
    conexion = obtener_conexion()

    try:
        with conexion:
            conexion.execute(
                """
                CREATE TABLE IF NOT EXISTS categorias (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nombre TEXT NOT NULL UNIQUE,
                    presupuesto_mensual REAL NOT NULL DEFAULT 0
                );
                """
            )

            conexion.execute(
                """
                CREATE TABLE IF NOT EXISTS metodos_pago (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nombre TEXT NOT NULL UNIQUE
                );
                """
            )

            conexion.execute(
                """
                CREATE TABLE IF NOT EXISTS gastos (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    fecha TEXT NOT NULL,
                    monto REAL NOT NULL,
                    descripcion TEXT,
                    categoria_id INTEGER NOT NULL,
                    metodo_pago_id INTEGER NOT NULL,
                    origen TEXT NOT NULL DEFAULT 'manual',
                    referencia_externa TEXT UNIQUE,
                    FOREIGN KEY (categoria_id) REFERENCES categorias(id),
                    FOREIGN KEY (metodo_pago_id) REFERENCES metodos_pago(id)
                );
                """
            )

            conexion.execute(
                "CREATE INDEX IF NOT EXISTS idx_gastos_fecha ON gastos(fecha);"
            )
            conexion.execute(
                "CREATE INDEX IF NOT EXISTS idx_gastos_categoria ON gastos(categoria_id);"
            )
            conexion.execute(
                "CREATE INDEX IF NOT EXISTS idx_gastos_metodo ON gastos(metodo_pago_id);"
            )

            conexion.executemany(
                "INSERT OR IGNORE INTO categorias (nombre) VALUES (?);",
                [(categoria,) for categoria in CATEGORIAS_INICIALES],
            )

            conexion.executemany(
                "INSERT OR IGNORE INTO metodos_pago (nombre) VALUES (?);",
                [(metodo,) for metodo in METODOS_PAGO_INICIALES],
            )
    finally:
        conexion.close()

if __name__ == "__main__":
    inicializar_db()
    print(f"Base de datos inicializada correctamente en: {DB_PATH}")