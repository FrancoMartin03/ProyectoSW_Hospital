from dataclasses import dataclass
from src.core.modelos.solicitudes.solicitudComida import SolicitudComida
@dataclass
class SolicitudDTO:
    dni: str
    nombre: str
    tipoComida: str
    tipoMenu: str
    condicion: str


    @staticmethod
    def from_entity(solicitud: SolicitudComida) -> 'SolicitudDTO':
        return SolicitudDTO(
            dni= solicitud.persona_dni,
            nombre= solicitud.persona.nombreCompleto,
            tipoComida=solicitud.menu.tipoComida.value,
            tipoMenu=solicitud.tipoMenu.tipo.value,
            condicion=solicitud.condicion.value       )