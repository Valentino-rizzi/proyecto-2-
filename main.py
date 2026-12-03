from os import getenv

import mysql.connector

from Clases.menu import Menu

# Obtiene los datos del entorno o usa valores por defecto si no están definidos
config = {
    "user": getenv("MYSQL_USER", "root"),
    "password": getenv("MYSQL_PASSWORD", ""),
    "host": getenv("MYSQL_HOST", "localhost"),
    "port": getenv("MYSQL_PORT", "3306"),
    "database": getenv("MYSQL_DATABASE", "transporte"),
}

# Funcion principal que establece la conexion con la base de datos y ejecuta el menu
def main():
    try:
        with mysql.connector.connect(**config) as conexion:
            Menu(conexion).ejecutar()
    except mysql.connector.Error as error:
        print(f"No se pudo conectar a MySQL: {error}")
        return
    except (EOFError, KeyboardInterrupt):
        print("\nPrograma finalizado.")


# Si este archivo se ejecuta, llama a la función main
if __name__ == "__main__":
    main()
