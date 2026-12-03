from dataclasses import dataclass


@dataclass
class Cliente:
    dni: str
    nombre: str
    telefono: str | None = None
    email: str | None = None
