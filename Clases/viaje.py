from decimal import Decimal


class Viaje:
    def __init__(
        self,
        cliente,
        vehiculo,
        origen,
        destino,
        fecha_salida,
        fecha_prevista_entrega,
        tarifa_por_km,
        cargas=None,
        id=None,
        fecha_real_entrega=None,
        km_recorridos=None,
        penalidad=None,
    ):
        self.cliente = cliente
        self.vehiculo = vehiculo
        self.origen = origen
        self.destino = destino
        self.fecha_salida = fecha_salida
        self.fecha_prevista_entrega = fecha_prevista_entrega
        self.tarifa_por_km = tarifa_por_km
        self.cargas = [] if cargas is None else cargas
        self.id = id
        self.fecha_real_entrega = fecha_real_entrega
        self.km_recorridos = km_recorridos
        self.penalidad = penalidad

    def peso_total_kg(self):
        return sum((detalle.peso_kg for detalle in self.cargas), Decimal("0"))

    def excede_capacidad(self):
        return self.peso_total_kg() > self.vehiculo.cap_max_kg

    def fue_entregado_con_demora(self):
        return (
            self.fecha_real_entrega is not None
            and self.fecha_real_entrega > self.fecha_prevista_entrega
        )
