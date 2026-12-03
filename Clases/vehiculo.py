class Vehiculo:
    def __init__(
        self,
        patente,
        marca,
        modelo,
        tipo_vehiculo,
        cap_max_kg,
        estado_operativo,
        km_actual,
        valor_reposicion,
    ):
        self.patente = patente
        self.marca = marca
        self.modelo = modelo
        self.tipo_vehiculo = tipo_vehiculo
        self.cap_max_kg = cap_max_kg
        self.estado_operativo = estado_operativo
        self.km_actual = km_actual
        self.valor_reposicion = valor_reposicion

    def esta_operativo(self):
        return self.estado_operativo == "operativo"
