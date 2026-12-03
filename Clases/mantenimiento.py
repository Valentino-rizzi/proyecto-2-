from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from typing import Literal

from Clases.vehiculo import Vehiculo


@dataclass
class Mantenimiento:
    vehiculo: Vehiculo
    fecha_entrada: date
    tipo: Literal["preventivo", "correctivo"]
    costo: Decimal
    id: int | None = None
    fecha_salida: date | None = None
    observaciones: str | None = None

    def esta_en_curso(self) -> bool:
        return self.fecha_salida is None
