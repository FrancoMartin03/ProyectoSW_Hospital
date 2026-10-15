from datetime import datetime
from sqlalchemy import DateTime, String, func, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship
from src.core.database import BaseModel

class Sector(BaseModel):
    __tablename__ = 'sector'

    sector_id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    descripcion: Mapped[str] = mapped_column(String(255), nullable=True)
    activo: Mapped[bool] = mapped_column(Boolean, default=True)
    fechaCreacion: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now())
    ultimaModificacion: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now(), onupdate=func.now())

    usuarios: Mapped[list["Usuario"]] = relationship("Usuario", back_populates="sector")
    personas: Mapped[list["Persona"]] = relationship("Persona", back_populates="sector")
    pedidos: Mapped[list["Pedido"]] = relationship("Pedido", back_populates="sector")
    cuotas: Mapped[list["Cuota"]] = relationship("Cuota", back_populates="sector")