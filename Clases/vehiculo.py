from dataclasses import dataclass
from decimal import Decimal


@dataclass
class Vehiculo:
    patente: str
    marca: str
    modelo: str
    tipo_vehiculo: str
    cap_max_kg: Decimal
    estado_operativo: str
    km_actual: Decimal
    valor_reposicion: Decimal

    def esta_operativo(self) -> bool:
        return self.estado_operativo == "operativo"
