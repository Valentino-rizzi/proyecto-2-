from dataclasses import dataclass


@dataclass
class Carga:
    nombre: str
    id: int | None = None
