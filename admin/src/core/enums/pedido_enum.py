import enum

class EstadoPedido(str, enum.Enum):
    CONFIRMADO = "Confirmado"
    AUTORIZADO = "Autorizado"
    RECHAZADO = "Rechazado"
