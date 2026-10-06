from dataclasses import dataclass

@dataclass
class PersonaEntregaDTO:
    dni: str
    tipoComida: str
    tipoMenu: str

@dataclass
class RegistrarEntregasDTO:
    personas: list[PersonaEntregaDTO]