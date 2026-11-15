from datetime import datetime
from typing import TYPE_CHECKING
from sqlalchemy import DateTime, String, func, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from src.core.database import BaseModel

if TYPE_CHECKING:
    from src.core.modelos.autorizaciones.autorizacion import Autorizacion
    from src.core.modelos.personas.persona import Persona
    from src.core.modelos.solicitudes.solicitudComida import SolicitudComida
    from src.core.modelos.users.user import Usuario

class Entrega(BaseModel):
    __tablename__ = 'entrega'

    entrega_id: Mapped[int] = mapped_column(primary_key=True)
    autorizacion_id: Mapped[int] = mapped_column(ForeignKey('autorizacion.autorizacion_id'), nullable=False)
    usuario_id: Mapped[int] = mapped_column(ForeignKey('usuario.user_id'), nullable=False)
    persona_dni: Mapped[str] = mapped_column(String(20), ForeignKey('persona.dni'), nullable=False)
    solicitud_id: Mapped[int | None] = mapped_column(ForeignKey('solicitud_comida.solicitud_id'), nullable=True)
    responsable_dni: Mapped[str] = mapped_column(String(20), nullable=False)
    responsable_nombre: Mapped[str | None] = mapped_column(String(100), nullable=True)
    responsable_apellido: Mapped[str | None] = mapped_column(String(100), nullable=True)
    fechahora: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now())
    fechaCreacion: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now())
    ultimaModificacion: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now(), onupdate=func.now())

    autorizacion: Mapped["Autorizacion"] = relationship("Autorizacion", back_populates="entregas")
    usuario: Mapped["Usuario"] = relationship("Usuario", back_populates="entregas")
    persona: Mapped["Persona"] = relationship("Persona", back_populates="entregas", foreign_keys=[persona_dni])
    responsable: Mapped["Persona | None"] = relationship(
        "Persona",
        primaryjoin="Entrega.responsable_dni == Persona.dni",
        foreign_keys=[responsable_dni],
    )
    solicitud: Mapped["SolicitudComida | None"] = relationship("SolicitudComida")