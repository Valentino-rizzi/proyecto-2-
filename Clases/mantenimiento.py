class Mantenimiento:
    def __init__(
        self,
        vehiculo,
        fecha_entrada,
        tipo,
        costo,
        id=None,
        fecha_salida=None,
        observaciones=None,
    ):
        self.vehiculo = vehiculo
        self.fecha_entrada = fecha_entrada
        self.tipo = tipo
        self.costo = costo
        self.id = id
        self.fecha_salida = fecha_salida
        self.observaciones = observaciones

    def esta_en_curso(self):
        return self.fecha_salida is None
