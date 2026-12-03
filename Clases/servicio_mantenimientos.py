from Clases.catalogo import buscar_vehiculo
from Clases.mantenimiento import Mantenimiento
from transacciones import transaccion


class ServicioMantenimientos:
    def __init__(self, conexion):
        self.conexion = conexion

    def abrir(self, patente, fecha, tipo, costo, observaciones=None):
        if tipo not in ("preventivo", "correctivo") or costo < 0:
            return "Revisá el tipo de mantenimiento y el costo."
        with transaccion(self.conexion) as cursor:
            vehiculo = buscar_vehiculo(cursor, patente)
            if vehiculo is None:
                return "No existe un vehículo con esa patente."
            cursor.execute(
                "SELECT id FROM mantenimientos WHERE patente = %s AND fecha_salida IS NULL LIMIT 1",
                (patente,),
            )
            if cursor.fetchone():
                return "Ya hay un mantenimiento abierto para ese vehículo."
            if not vehiculo.esta_operativo():
                return "El vehículo debe estar operativo para abrir la intervención."
            mantenimiento = Mantenimiento(vehiculo, fecha, tipo, costo, observaciones=observaciones)
            cursor.execute(
                """
                INSERT INTO mantenimientos (patente, fecha_entrada, tipo, costo, observaciones)
                VALUES (%s, %s, %s, %s, %s)
                """,
                (patente, mantenimiento.fecha_entrada, mantenimiento.tipo,
                 mantenimiento.costo, mantenimiento.observaciones),
            )
            id_mantenimiento = cursor.lastrowid
            cursor.execute(
                "UPDATE flota SET estado_operativo = 'en_mantenimiento' WHERE patente = %s",
                (patente,),
            )
            return f"Mantenimiento registrado con ID {id_mantenimiento}."

    def cerrar(self, id_mantenimiento, fecha_salida):
        with transaccion(self.conexion) as cursor:
            cursor.execute("SELECT patente FROM mantenimientos WHERE id = %s", (id_mantenimiento,))
            fila = cursor.fetchone()
            if fila is None:
                return "No existe el mantenimiento."
            patente = fila["patente"]
            buscar_vehiculo(cursor, patente)

            cursor.execute(
                "SELECT fecha_entrada, fecha_salida FROM mantenimientos WHERE id = %s FOR UPDATE",
                (id_mantenimiento,),
            )
            mantenimiento = cursor.fetchone()
            if mantenimiento["fecha_salida"] is not None:
                return "El mantenimiento ya fue cerrado."
            if fecha_salida < mantenimiento["fecha_entrada"]:
                return "La salida debe ser igual o posterior a la entrada."
            cursor.execute(
                "UPDATE mantenimientos SET fecha_salida = %s WHERE id = %s",
                (fecha_salida, id_mantenimiento),
            )
            cursor.execute(
                """
                UPDATE flota SET estado_operativo = 'operativo'
                WHERE patente = %s AND estado_operativo = 'en_mantenimiento'
                  AND NOT EXISTS (
                      SELECT 1 FROM mantenimientos WHERE patente = %s AND fecha_salida IS NULL
                  )
                """,
                (patente, patente),
            )
            return "Mantenimiento cerrado."

    def listar(self):
        with transaccion(self.conexion) as cursor:
            cursor.execute("SELECT * FROM mantenimientos ORDER BY fecha_entrada DESC, id DESC")
            return cursor.fetchall()
