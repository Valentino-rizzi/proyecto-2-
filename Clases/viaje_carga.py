from dataclasses import dataclass
from decimal import Decimal

from Clases.carga import Carga


@dataclass
class ViajeCarga:
    carga: Carga
    peso_kg: Decimal
