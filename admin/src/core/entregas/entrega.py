from datetime import datetime
from sqlalchemy import DateTime, String, func, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from src.core.database import BaseModel

class Entrega(BaseModel):
    __tablename__ = 'entrega'

    entrega_id: Mapped[int] = mapped_column(primary_key=True)
    autorizacion_id: Mapped[int] = mapped_column(ForeignKey('autorizacion.autorizacion_id'), nullable=False)
    usuario_id: Mapped[int] = mapped_column(ForeignKey('usuario.user_id'), nullable=False)
    persona_dni: Mapped[str] = mapped_column(String(20), ForeignKey('persona.dni'), nullable=False)
    fechahora: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now())
    fechaCreacion: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now())
    ultimaModificacion: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now(), onupdate=func.now())

    autorizacion: Mapped["Autorizacion"] = relationship("Autorizacion", back_populates="entregas")
    usuario: Mapped["Usuario"] = relationship("Usuario", back_populates="entregas")
    persona: Mapped["Persona"] = relationship("Persona", back_populates="entregas")