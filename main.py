import mysql.connector

from Clases.vehiculo import Vehiculo

config = {
    'user': 'root',
    'password': '',
    'host': 'localhost',
    'database': 'transporte',
}

def listar_vehiculos(conexion) -> list[Vehiculo]:
    with conexion.cursor(dictionary=True) as cursor:
        cursor.execute(
            """
            SELECT patente, marca, modelo, tipo_vehiculo, cap_max_kg,
                   estado_operativo, km_actual, valor_reposicion
            FROM flota
            ORDER BY patente
            """
        )
        return [Vehiculo(**fila) for fila in cursor.fetchall()]


def main():
    with mysql.connector.connect(**config) as conexion:
        vehiculos = listar_vehiculos(conexion)

    if not vehiculos:
        print("No hay vehículos cargados en la flota.")
        return

    for vehiculo in vehiculos:
        print(f"{vehiculo.patente} | {vehiculo.marca} | {vehiculo.modelo}")


if __name__ == "__main__":
    main()
