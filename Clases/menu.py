from datetime import date
from decimal import Decimal, InvalidOperation

import mysql.connector

from Clases.catalogo import Catalogo
from Clases.carga import Carga
from Clases.cliente import Cliente
from Clases.servicio_mantenimientos import ServicioMantenimientos
from Clases.servicio_viajes import ServicioViajes
from Clases.vehiculo import Vehiculo
from reportes import REPORTES, obtener_reporte


def texto(etiqueta):
    while True:
        valor = input(f"{etiqueta}: ").strip()
        if valor:
            return valor
        print("Completá este dato.")


def numero(etiqueta, minimo=Decimal("0")):
    while True:
        try:
            valor = Decimal(input(f"{etiqueta}: ").strip().replace(",", "."))
        except InvalidOperation:
            print("Ingresá un número.")
            continue
        if valor.is_finite() and valor >= minimo and valor.as_tuple().exponent >= -2:
            return valor
        print(f"Ingresá un número desde {minimo} y con hasta dos decimales.")


def fecha(etiqueta):
    while True:
        try:
            return date.fromisoformat(texto(f"{etiqueta} (AAAA-MM-DD)"))
        except ValueError:
            print("Ingresá una fecha en formato AAAA-MM-DD.")


def mostrar(filas):
    if not filas:
        print("No hay registros.")
        return
    print(" | ".join(filas[0]))
    for fila in filas:
        print(" | ".join("" if valor is None else str(valor) for valor in fila.values()))


class Menu:
    def __init__(self, conexion):
        self.conexion = conexion
        self.catalogo = Catalogo(conexion)
        self.viajes = ServicioViajes(conexion)
        self.mantenimientos = ServicioMantenimientos(conexion)

    def listar_flota(self):
        mostrar([vars(vehiculo) for vehiculo in self.catalogo.listar_vehiculos()])

    def alta_vehiculo(self):
        vehiculo = Vehiculo(
            texto("Patente").upper(), texto("Marca"), texto("Modelo"),
            texto("Tipo de vehículo"), numero("Capacidad en kg", Decimal("0.01")),
            "operativo", numero("Kilometraje actual"), numero("Valor de reposición"),
        )
        self.catalogo.agregar_vehiculo(vehiculo)
        print("Vehículo guardado.")

    def listar_clientes(self):
        mostrar([vars(cliente) for cliente in self.catalogo.listar_clientes()])

    def alta_cliente(self):
        cliente = Cliente(
            texto("DNI"), texto("Nombre"),
            input("Teléfono (opcional): ").strip() or None,
            input("Correo (opcional): ").strip() or None,
        )
        self.catalogo.agregar_cliente(cliente)
        print("Cliente guardado.")

    def historial_cliente(self):
        mostrar(self.viajes.listar(texto("DNI")))

    def actualizar_contacto(self):
        dni = texto("DNI")
        telefono = input("Teléfono (Enter para dejarlo vacío): ").strip() or None
        email = input("Correo (Enter para dejarlo vacío): ").strip() or None
        print(self.catalogo.actualizar_contacto(dni, telefono, email))

    def alta_carga(self):
        id_carga = self.catalogo.agregar_carga(Carga(texto("Nombre de la carga")))
        print(f"Carga registrada con ID {id_carga}.")

    def registrar_viaje(self):
        dni = texto("DNI del cliente")
        patente = texto("Patente").upper()
        origen = texto("Origen")
        destino = texto("Destino")
        salida = fecha("Fecha de salida")
        entrega = fecha("Fecha prevista de entrega")
        tarifa = numero("Tarifa por kilómetro")
        mostrar([vars(carga) for carga in self.catalogo.listar_cargas()])
        pesos = {}
        while True:
            entrada = input("ID de carga (Enter para terminar): ").strip()
            if not entrada:
                break
            if not entrada.isascii() or not entrada.isdigit():
                print("Ingresá un ID numérico.")
                continue
            id_carga = int(entrada)
            if id_carga in pesos:
                print("Ese tipo de carga ya está incluido.")
                continue
            pesos[id_carga] = numero("Peso en kg", Decimal("0.01"))
        print(self.viajes.registrar(dni, patente, origen, destino, salida, entrega, tarifa, pesos))

    def listar_viajes(self):
        mostrar(self.viajes.listar())

    def cerrar_viaje(self):
        print(self.viajes.cerrar(
            int(texto("ID del viaje")), fecha("Fecha real de entrega"),
            numero("Kilómetros recorridos"),
        ))

    def listar_mantenimientos(self):
        mostrar(self.mantenimientos.listar())

    def abrir_mantenimiento(self):
        print(self.mantenimientos.abrir(
            texto("Patente").upper(), fecha("Fecha de entrada"),
            texto("Tipo (preventivo o correctivo)").lower(), numero("Costo"),
            input("Observaciones (opcional): ").strip() or None,
        ))

    def cerrar_mantenimiento(self):
        print(self.mantenimientos.cerrar(
            int(texto("ID del mantenimiento")), fecha("Fecha de salida")
        ))

    def reportes(self):
        for indice, (titulo, _) in enumerate(REPORTES, start=1):
            print(f"{indice}. {titulo}")
        opcion = int(texto("Reporte"))
        if 1 <= opcion <= len(REPORTES):
            mostrar(obtener_reporte(self.conexion, opcion - 1))
        else:
            print("Elegí un número de reporte válido.")

    def ejecutar(self):
        opciones = (
            ("Listar flota", self.listar_flota),
            ("Dar de alta un vehículo", self.alta_vehiculo),
            ("Listar clientes", self.listar_clientes),
            ("Dar de alta un cliente", self.alta_cliente),
            ("Actualizar contacto de un cliente", self.actualizar_contacto),
            ("Consultar historial por DNI", self.historial_cliente),
            ("Dar de alta un tipo de carga", self.alta_carga),
            ("Listar viajes", self.listar_viajes),
            ("Registrar un viaje", self.registrar_viaje),
            ("Cerrar un viaje", self.cerrar_viaje),
            ("Listar mantenimientos", self.listar_mantenimientos),
            ("Abrir un mantenimiento", self.abrir_mantenimiento),
            ("Cerrar un mantenimiento", self.cerrar_mantenimiento),
            ("Ver reportes", self.reportes),
        )
        while True:
            print("\nGestión de transporte")
            for indice, (titulo, _) in enumerate(opciones, start=1):
                print(f"{indice}. {titulo}")
            print("0. Salir")
            try:
                opcion = int(texto("Opción"))
                if opcion == 0:
                    return
                if 1 <= opcion <= len(opciones):
                    opciones[opcion - 1][1]()
                else:
                    print("Elegí una opción del menú.")
            except ValueError:
                print("Ingresá un número entero para la opción o el ID.")
            except mysql.connector.Error as error:
                print(f"MySQL informó un error. {error}")
