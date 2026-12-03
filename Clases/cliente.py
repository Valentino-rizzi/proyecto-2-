class Cliente:
    def __init__(self, dni, nombre, telefono=None, email=None):
        self.dni = dni
        self.nombre = nombre
        self.telefono = telefono
        self.email = email
