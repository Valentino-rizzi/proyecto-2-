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
    """Solicita un texto obligatorio y lo devuelve sin espacios externos.
    Parámetros:
        etiqueta: texto que se muestra antes de pedir el valor.
    """
    while True:
        valor = input(f"{etiqueta}: ").strip()
        if valor:
            return valor
        print("Completá este dato.")


def numero(etiqueta, minimo=Decimal("0")):
    """Solicita un número válido, con un mínimo y hasta dos decimales.
    Parámetros:
        etiqueta: texto que se muestra antes de pedir el valor.
        minimo: valor mínimo permitido; por defecto es 0.
    """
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
    """Solicita una fecha y la convierte al tipo `date` de Python.
    Parámetros:
        etiqueta: texto que se muestra antes de pedir la fecha.
    """
    while True:
        try:
            return date.fromisoformat(texto(f"{etiqueta} (AAAA-MM-DD)"))
        except ValueError:
            print("Ingresá una fecha en formato AAAA-MM-DD.")


def mostrar(filas):
    """Muestra una lista de filas en forma de tabla simple.
    Parámetros:
        filas: lista de diccionarios cuyos datos se imprimen por pantalla.
    """
    if not filas:
        print("No hay registros.")
        return
    print(" | ".join(filas[0]))
    for fila in filas:
        print(" | ".join("" if valor is None else str(valor) for valor in fila.values()))


class Menu:
    def __init__(self, conexion):
        """Inicializa el menú y sus servicios de acceso a la base de datos.
        Parámetros:
            conexion: conexión ativa a la base de datos MySQL.
        """
        self.conexion = conexion
        self.catalogo = Catalogo(conexion)
        self.viajes = ServicioViajes(conexion)
        self.mantenimientos = ServicioMantenimientos(conexion)

    def listar_flota(self):
        
        """Obtiene y muestra todos los vehículos registrados en la flota. 
        No recibe parámetros adicionales; utiliza la conexión guardada en el objeto y el catálogo de vehículos. """
        mostrar([vars(vehiculo) for vehiculo in self.catalogo.listar_vehiculos()])

    def alta_vehiculo(self):
        """Solicita los datos de un vehículo, lo crea y lo guarda.

        No recibe parámetros adicionales: todos los datos se solicitan por teclado y se envían al catálogo. """
        vehiculo = Vehiculo(
            texto("Patente").upper(), texto("Marca"), texto("Modelo"),
            texto("Tipo de vehículo"), numero("Capacidad en kg", Decimal("0.01")),
            "operativo", numero("Kilometraje actual"), numero("Valor de reposición"),
        )
        self.catalogo.agregar_vehiculo(vehiculo)
        print("Vehículo guardado.")

    def listar_clientes(self):
        """Obtiene y muestra todos los clientes registrados.

        No recibe parámetros adicionales; consulta el catálogo asociado al menú. """
        mostrar([vars(cliente) for cliente in self.catalogo.listar_clientes()])

    def alta_cliente(self):
        """Solicita los datos de un cliente, lo crea y lo guarda.

        No recibe parámetros adicionales: los datos se ingresan por teclado. """
        
        cliente = Cliente(
            texto("DNI"), texto("Nombre"),
            input("Teléfono (opcional): ").strip() or None,
            input("Correo (opcional): ").strip() or None,
        )
        self.catalogo.agregar_cliente(cliente)
        print("Cliente guardado.")

    def historial_cliente(self):
        """Solicita un DNI y muestra el historial de viajes del cliente.
        No recibe parámetros adicionales; el DNI se solicita por teclado. """
        
        mostrar(self.viajes.listar(texto("DNI")))

    def actualizar_contacto(self):
        """Actualiza el teléfono y el correo electrónico de un cliente.

        No recibe parámetros adicionales; solicita por teclado el DNI y los nuevos datos de contacto. """
        
        dni = texto("DNI")
        telefono = input("Teléfono (Enter para dejarlo vacío): ").strip() or None
        email = input("Correo (Enter para dejarlo vacío): ").strip() or None
        print(self.catalogo.actualizar_contacto(dni, telefono, email))

    def alta_carga(self):
        """Solicita el nombre de un tipo de carga y lo registra.

        No recibe parámetros adicionales; devuelve por pantalla el ID asignado a la nueva carga."""
        
        id_carga = self.catalogo.agregar_carga(Carga(texto("Nombre de la carga")))
        print(f"Carga registrada con ID {id_carga}.")

    def registrar_viaje(self):
        """Solicita los datos de un viaje y lo registra con sus cargas.

        No recibe parámetros adicionales; solicita cliente, vehículo, fechas, tarifa y los pesos de las cargas por teclado. """
        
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
        """Obtiene y muestra todos los viajes registrados.

        No recibe parámetros adicionales; utiliza el servicio de viajes del menú. """
        
        mostrar(self.viajes.listar())

    def cerrar_viaje(self):
        """Cierra un viaje registrando su entrega real y los kilómetros.

        No recibe parámetros adicionales; solicita por teclado el ID del viaje, la fecha real de entrega y los kilómetros recorridos. """
        
        print(self.viajes.cerrar(
            int(texto("ID del viaje")), fecha("Fecha real de entrega"),
            numero("Kilómetros recorridos"),
        ))

    def listar_mantenimientos(self):
        """Obtiene y muestra todos los mantenimientos registrados.

        No recibe parámetros adicionales; utiliza el servicio de mantenimientos del menú. """
        mostrar(self.mantenimientos.listar())

    def abrir_mantenimiento(self):
        """Registra la apertura de un mantenimiento para un vehículo.

        No recibe parámetros adicionales; solicita patente, fecha, tipo, costo y observaciones por teclado. """
        
        print(self.mantenimientos.abrir(
            texto("Patente").upper(), fecha("Fecha de entrada"),
            texto("Tipo (preventivo o correctivo)").lower(), numero("Costo"),
            input("Observaciones (opcional): ").strip() or None,
        ))

    def cerrar_mantenimiento(self):
        """Cierra un mantenimiento registrando su fecha de salida.

        No recibe parámetros adicionales; solicita por teclado el ID del mantenimiento y la fecha de salida. """
        print(self.mantenimientos.cerrar(
            int(texto("ID del mantenimiento")), fecha("Fecha de salida")
        ))

    def reportes(self):
        """Muestra los reportes disponibles y ejecuta el elegido.

        No recibe parámetros adicionales; solicita por teclado el número del reporte y muestra sus resultados. """
        for indice, (titulo, _) in enumerate(REPORTES, start=1):
            print(f"{indice}. {titulo}")
        opcion = int(texto("Reporte"))
        if 1 <= opcion <= len(REPORTES):
            mostrar(obtener_reporte(self.conexion, opcion - 1))
        else:
            print("Elegí un número de reporte válido.")

    def ejecutar(self):
        """Ejecuta el menú principal hasta que el usuario elige salir.

        No recibe parámetros adicionales; muestra las opciones, ejecuta la operación seleccionada y controla errores de entrada y de MySQL. """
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
