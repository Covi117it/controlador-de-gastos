from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "gastos.db"

MONEDA = "DOP"

CATEGORIAS_INICIALES = (
    "Comida",
    "Transporte",
    "Servicios",
    "Salud",
    "Ocio",
    "Retiros",
    "Otros",
)

METODOS_PAGO_INICIALES = (
    "Tarjeta de Débito",
    "Efectivo",
    "Transferencia",
)

OPCIONES_POR_PAGINA = (15, 25, 50, 100)
GASTOS_POR_PAGINA_DEFECTO = 25
MAX_GASTOS_POR_PAGINA = 100