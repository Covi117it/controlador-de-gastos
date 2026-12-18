from dataclasses import dataclass

@dataclass
class Gasto:
     """Representa un gasto dentro del sistema."""
     fecha: str
     monto: float
     categoria_id: int
     metodo_pago_id: int
     descripcion: str = ""
     origen: str = "manual"
     referencia_externa: str | None = None
     id: int | None = None