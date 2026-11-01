from dataclasses import dataclass
import datetime

@dataclass
class PersonaEntregaDTO:
    person_id: str | None
    tipo_comida: str | None

@dataclass
class ResponsableEntregaDTO:
    person_id: str | None = None
    dni: str | None = None
    nombre: str | None = None
    apellido: str | None = None

@dataclass
class RegistrarEntregasDTO:
    personas: list[PersonaEntregaDTO]
    responsable: ResponsableEntregaDTO | None = None

    @classmethod
    def from_payload(cls, payload: dict) -> "RegistrarEntregasDTO":
        raw_personas = payload["personas"]
        personas = []
        for raw_persona in raw_personas:
            if not isinstance(raw_persona, dict):
                raise TypeError("Cada persona debe ser un objeto JSON.")
            personas.append(
                PersonaEntregaDTO(
                    person_id=raw_persona.get("person_id", raw_persona.get("dni")),
                    tipo_comida=raw_persona.get(
                        "tipo_comida", raw_persona.get("tipoComida")
                    ),
                )
            )

        included_people = {
            person.person_id
            for person in personas
            if isinstance(person.person_id, str)
        }
        responsable = None
        if len(included_people) > 1:
            raw_responsable = payload.get("responsable")
            if raw_responsable is not None:
                if not isinstance(raw_responsable, dict):
                    raise TypeError("El responsable debe ser un objeto JSON.")
                responsable = ResponsableEntregaDTO(**raw_responsable)

        return cls(personas=personas, responsable=responsable)

@dataclass
class EntregaRegistradaDTO:
     usuario_dni: str #DNI de usuario que registró la entrega
     responsable_dni: str #DNI del responsable de retiro de la comida
     persona_dni: str #DNI de la persona que solicitó/le peretenece la comida
     tipo_comida: str
     tipo_menu: str
     fechahora: datetime
     sector: str
     responsable_nombre: str | None = None
     responsable_apellido: str | None = None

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
     
