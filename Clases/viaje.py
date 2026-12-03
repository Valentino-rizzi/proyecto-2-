from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal

from Clases.cliente import Cliente
from Clases.vehiculo import Vehiculo
from Clases.viaje_carga import ViajeCarga


@dataclass
class Viaje:
    cliente: Cliente
    vehiculo: Vehiculo
    origen: str
    destino: str
    fecha_salida: date
    fecha_prevista_entrega: date
    tarifa_por_km: Decimal
    cargas: list[ViajeCarga] = field(default_factory=list)
    id: int | None = None
    fecha_real_entrega: date | None = None
    km_recorridos: Decimal | None = None
    penalidad: Decimal | None = None

    def peso_total_kg(self) -> Decimal:
        return sum((detalle.peso_kg for detalle in self.cargas), Decimal("0"))

    def excede_capacidad(self) -> bool:
        return self.peso_total_kg() > self.vehiculo.cap_max_kg

    def fue_entregado_con_demora(self) -> bool:
        return (
            self.fecha_real_entrega is not None
            and self.fecha_real_entrega > self.fecha_prevista_entrega
        )
