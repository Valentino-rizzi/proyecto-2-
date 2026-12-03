import mysql.connector

config = {
    'user': 'root',
    'password': '',
    'host': 'localhost',
    'database': 'transporte',
}

def listar_vehiculos(conexion):
    with conexion.cursor() as cursor:
        cursor.execute("SELECT patente, marca, modelo FROM flota ORDER BY patente")
        return cursor.fetchall()


def main():
    with mysql.connector.connect(**config) as conexion:
        vehiculos = listar_vehiculos(conexion)

    if not vehiculos:
        print("No hay vehículos cargados en la flota.")
        return

    for patente, marca, modelo in vehiculos:
        print(f"{patente} | {marca} | {modelo}")


if __name__ == "__main__":
    main()
