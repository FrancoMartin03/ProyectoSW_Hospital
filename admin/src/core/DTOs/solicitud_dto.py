from dataclasses import dataclass
from src.core.modelos.solicitudes.solicitudComida import SolicitudComida
@dataclass
class SolicitudDTO:
    dni: str
    nombre: str
    tipoComida: str
    tipoMenu: str
    condicion: str | None


    @staticmethod
    def from_entity(solicitud: SolicitudComida) -> 'SolicitudDTO':
        return SolicitudDTO(
            dni= solicitud.persona_dni,
            nombre= solicitud.persona.nombreCompleto,
            tipoComida=solicitud.menu.tipoComida.value,
            tipoMenu=solicitud.tipoMenu.tipo.value,
            condicion=solicitud.condicion.value   
            if solicitud.condicion is not None else None)