from Clases.carga import Carga
from Clases.cliente import Cliente
from Clases.vehiculo import Vehiculo
from transacciones import transaccion


def buscar_vehiculo(cursor, patente):
    # Bloqueamos la fila hasta que termine la transacción para evitar que se cambie el estado del vehículo mientras se le asigna un viaje.
    cursor.execute("SELECT * FROM flota WHERE patente = %s FOR UPDATE", (patente,))
    fila = cursor.fetchone()
    if fila is None:
        return None
    return Vehiculo(**fila)


class Catalogo:
    def __init__(self, conexion):
        self.conexion = conexion

    def listar_vehiculos(self):
        with transaccion(self.conexion) as cursor:
            cursor.execute("SELECT * FROM flota ORDER BY patente")
            return [Vehiculo(**fila) for fila in cursor.fetchall()]

    def listar_clientes(self):
        with transaccion(self.conexion) as cursor:
            cursor.execute("SELECT * FROM clientes ORDER BY nombre, dni")
            return [Cliente(**fila) for fila in cursor.fetchall()]

    def listar_cargas(self):
        with transaccion(self.conexion) as cursor:
            cursor.execute("SELECT id, nombre FROM cargas ORDER BY id")
            return [Carga(**fila) for fila in cursor.fetchall()]

    def agregar_vehiculo(self, vehiculo):
        with transaccion(self.conexion) as cursor:
            cursor.execute(
                """
                INSERT INTO flota (patente, marca, modelo, tipo_vehiculo, cap_max_kg, estado_operativo, km_actual, valor_reposicion)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                """,
                (vehiculo.patente, vehiculo.marca, vehiculo.modelo, vehiculo.tipo_vehiculo,
                vehiculo.cap_max_kg, vehiculo.estado_operativo, vehiculo.km_actual,
                vehiculo.valor_reposicion),
            )

    def agregar_cliente(self, cliente):
        with transaccion(self.conexion) as cursor:
            cursor.execute(
                "INSERT INTO clientes (dni, nombre, telefono, email) VALUES (%s, %s, %s, %s)",
                (cliente.dni, cliente.nombre, cliente.telefono, cliente.email),
            )

    def agregar_carga(self, carga):
        with transaccion(self.conexion) as cursor:
            cursor.execute("INSERT INTO cargas (nombre) VALUES (%s)", (carga.nombre,))
            return cursor.lastrowid

    def actualizar_contacto(self, dni, telefono, email):
        with transaccion(self.conexion) as cursor:
            cursor.execute("SELECT dni FROM clientes WHERE dni = %s", (dni,))
            if cursor.fetchone() is None:
                return "No existe un cliente con ese DNI."
            cursor.execute(
                "UPDATE clientes SET telefono = %s, email = %s WHERE dni = %s",
                (telefono, email, dni),
            )
            return "Contacto actualizado."
