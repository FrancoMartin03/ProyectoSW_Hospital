import enum

class EstadoPedido(str, enum.Enum):
    PENDIENTE = "Pendiente"
    AUTORIZADO = "Autorizado"
    RECHAZADO = "Rechazado"
