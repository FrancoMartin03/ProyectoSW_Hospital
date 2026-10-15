from dataclasses import dataclass
import datetime

@dataclass
class PersonaEntregaDTO:
    dni: str
    responsable_dni: str
    tipoComida: str
    tipoMenu: str

@dataclass
class RegistrarEntregasDTO:
    personas: list[PersonaEntregaDTO]

@dataclass
class EntregaRegistradaDTO:
     usuario_dni: str #DNI de usuario que registró la entrega
     responsable_dni: str #DNI del responsable de retiro de la comida
     persona_dni: str #DNI de la persona que solicitó/le peretenece la comida
     tipo_comida: str
     tipo_menu: str
     fechahora: datetime
     sector: str

@dataclass
class EntregaListadoDTO:
    entrega_id: int
    fecha_retiro: str
    sector: str
    tipo_comida: str | None
    responsable_dni: str | None

@dataclass
class EntregaDetalleDTO:
    fecha_hora_entrega: str
    persona_dni: str
    persona_nombre: str
    responsable_dni: str | None
    responsable_nombre: str | None
    sector_nombre: str
     
