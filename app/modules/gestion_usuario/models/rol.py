from enum import Enum

class Role(str, Enum):
    ADMIN = "1"
    ANALISTA_FLOTA = "2"
    SERVICIO_CLIENTE = "3"