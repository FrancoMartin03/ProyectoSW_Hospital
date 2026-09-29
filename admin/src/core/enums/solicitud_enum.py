import enum

class CondicionSolicitud(str, enum.Enum):
    REGULAR = "Regular"
    EXCEPCION = "Excepción"