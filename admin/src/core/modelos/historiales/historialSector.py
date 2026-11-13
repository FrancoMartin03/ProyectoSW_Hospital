from sqlalchemy import DateTime, String, func, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime
from src.core.database import BaseModel

class HistorialSector(BaseModel):
    __tablename__ = 'historial_sector'

    id: Mapped[int] = mapped_column(primary_key=True)
    persona_dni: Mapped[str] = mapped_column(String(20), ForeignKey('persona.dni', ondelete='CASCADE', onupdate='CASCADE'), nullable=False)
    sector_id: Mapped[int] = mapped_column(ForeignKey('sector.sector_id', ondelete='RESTRICT'), nullable=False)
    
    fecha_desde: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now())
    fecha_hasta: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)  # NULL = actual

    persona: Mapped["Persona"] = relationship("Persona", back_populates="historial_sectores")
    sector: Mapped["Sector"] = relationship("Sector")