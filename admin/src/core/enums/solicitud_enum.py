import enum

class CondicionSolicitud(str, enum.Enum):
    REGULAR = "Regular"
    EXCEPCION = "Excepción"

class EstadoSolicitud(str, enum.Enum): #para filtro de resumenes
  PENDIENTE = "Pendiente"
  AUTORIZADA = "Autorizada"
  RECHAZADA = "Rechazada"
  ENTREGADA = "Entregada" 