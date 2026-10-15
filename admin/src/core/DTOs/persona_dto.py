from dataclasses import dataclass
from src.core.modelos.personas.persona import Persona
@dataclass
class PersonaDTO:
    nombreCompleto: str
    tipoPersona: str

    @staticmethod
    def from_entity(persona : Persona) -> 'PersonaDTO':
        return PersonaDTO(
            nombreCompleto=persona.nombreCompleto,
            tipoPersona=persona.tipo.TipoPersona
        )