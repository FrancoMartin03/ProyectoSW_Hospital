from sqlalchemy import String, Table, Column, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from src.core.database import BaseModel

class TipoPersona(BaseModel):
    __tablename__ = 'tipo_persona'

    tipo_persona_id: Mapped[int] = mapped_column(primary_key=True)
    TipoPersona: Mapped[str] = mapped_column(String(50), nullable=False)
    
    personas: Mapped[list["Persona"]] = relationship("Persona", back_populates="tipo")