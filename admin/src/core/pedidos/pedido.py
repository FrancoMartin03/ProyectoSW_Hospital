from datetime import datetime
from sqlalchemy import DateTime, String, func, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from src.core.database import BaseModel

class Pedido(BaseModel):
    __tablename__ = 'pedido'

    pedido_id: Mapped[int] = mapped_column(primary_key=True)
    Fecha: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now())
    usuario_id: Mapped[int] = mapped_column(ForeignKey('usuario.user_id'), nullable=False)
    sector_id: Mapped[int] = mapped_column(ForeignKey('sector.sector_id'), nullable=False)
    estado: Mapped[str] = mapped_column(String(50), nullable=False)
    fechaCreacion: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now())
    ultimaModificacion: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now(), onupdate=func.now())

    sector: Mapped["Sector"] = relationship("Sector", back_populates="pedidos")
    usuario: Mapped["Usuario"] = relationship("Usuario", back_populates="pedidos")
    solicitudes: Mapped[list["SolicitudComida"]] = relationship("SolicitudComida", back_populates="pedido")