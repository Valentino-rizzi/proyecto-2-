from decimal import Decimal, ROUND_HALF_UP

from Clases.catalogo import buscar_vehiculo
from Clases.carga import Carga
from Clases.cliente import Cliente
from Clases.viaje import Viaje
from Clases.viaje_carga import ViajeCarga
from transacciones import transaccion


class ServicioViajes:
    TASA_DIARIA_DEMORA = Decimal("0.05")

    def __init__(self, conexion):
        self.conexion = conexion

    def registrar(self, dni, patente, origen, destino, salida, entrega, tarifa, pesos):
        if entrega < salida:
            return "La entrega prevista debe ser igual o posterior a la salida."
        if tarifa < 0 or not pesos or any(peso <= 0 for peso in pesos.values()):
            return "Ingresá una tarifa válida y al menos una carga de peso positivo."

        with transaccion(self.conexion) as cursor:
            vehiculo = buscar_vehiculo(cursor, patente)
            if vehiculo is None:
                return "No existe un vehículo con esa patente."
            cursor.execute(
                "SELECT id FROM mantenimientos WHERE patente = %s AND fecha_salida IS NULL LIMIT 1",
                (patente,),
            )
            if cursor.fetchone() or not vehiculo.esta_operativo():
                return "El vehículo no está habilitado para nuevos viajes."

            cursor.execute("SELECT * FROM clientes WHERE dni = %s", (dni,))
            fila = cursor.fetchone()
            if fila is None:
                return "No existe un cliente con ese DNI."
            cliente = Cliente(**fila)

            cargas = []
            for id_carga, peso in pesos.items():
                cursor.execute("SELECT id, nombre FROM cargas WHERE id = %s", (id_carga,))
                fila = cursor.fetchone()
                if fila is None:
                    return f"No existe el tipo de carga {id_carga}."
                cargas.append(ViajeCarga(Carga(**fila), peso))

            viaje = Viaje(cliente, vehiculo, origen, destino, salida, entrega, tarifa, cargas)
            if viaje.excede_capacidad():
                return (
                    f"Peso total {viaje.peso_total_kg()} kg. Capacidad {vehiculo.cap_max_kg} kg."
                )

            cursor.execute(
                """
                INSERT INTO viajes (cliente_dni, patente, origen, destino, fecha_salida,
                                    fecha_prevista_entrega, tarifa_por_km)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                """,
                (dni, patente, origen, destino, salida, entrega, tarifa),
            )
            id_viaje = cursor.lastrowid
            cursor.executemany(
                "INSERT INTO viaje_cargas (id_viaje, id_carga, peso_kg) VALUES (%s, %s, %s)",
                [(id_viaje, detalle.carga.id, detalle.peso_kg) for detalle in viaje.cargas],
            )
            return f"Viaje registrado con ID {id_viaje}."

    def cerrar(self, id_viaje, fecha_real, kilometros):
        if kilometros < 0:
            return "Los kilómetros no pueden ser negativos."
        with transaccion(self.conexion) as cursor:
            cursor.execute("SELECT * FROM viajes WHERE id = %s FOR UPDATE", (id_viaje,))
            viaje = cursor.fetchone()
            if viaje is None:
                return "No existe el viaje."
            if viaje["fecha_real_entrega"] is not None:
                return "El viaje ya fue cerrado."
            if fecha_real < viaje["fecha_salida"]:
                return "La entrega real debe ser igual o posterior a la salida."

            dias_demora = max(0, (fecha_real - viaje["fecha_prevista_entrega"]).days)
            bruto = kilometros * viaje["tarifa_por_km"]
            # La consigna deja abierta la fórmula. El descuento se limita al ingreso bruto.
            tasa = min(Decimal(1), dias_demora * self.TASA_DIARIA_DEMORA)
            penalidad = (bruto * tasa).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            cursor.execute(
                """
                UPDATE viajes SET fecha_real_entrega = %s, km_recorridos = %s, penalidad = %s
                WHERE id = %s
                """,
                (fecha_real, kilometros, penalidad, id_viaje),
            )
            cursor.execute(
                "UPDATE flota SET km_actual = km_actual + %s WHERE patente = %s",
                (kilometros, viaje["patente"]),
            )
            return f"Viaje cerrado. Penalidad {penalidad:.2f}."

    def listar(self, dni=None):
        with transaccion(self.conexion) as cursor:
            cursor.execute(
                """
                SELECT v.id, v.cliente_dni, c.nombre AS cliente, v.patente,
                       v.origen, v.destino, v.fecha_salida, v.fecha_prevista_entrega,
                       v.tarifa_por_km, v.fecha_real_entrega, v.km_recorridos, v.penalidad,
                       COALESCE(p.peso_kg, 0) AS peso_kg
                FROM viajes v
                JOIN clientes c ON c.dni = v.cliente_dni
                LEFT JOIN (
                    SELECT id_viaje, SUM(peso_kg) AS peso_kg
                    FROM viaje_cargas GROUP BY id_viaje
                ) p ON p.id_viaje = v.id
                WHERE (%s IS NULL OR v.cliente_dni = %s)
                ORDER BY v.fecha_salida DESC, v.id DESC
                """,
                (dni, dni),
            )
            return cursor.fetchall()
