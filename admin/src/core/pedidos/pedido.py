from datetime import date, datetime
from sqlalchemy import Date, DateTime, ForeignKey, String, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from src.core.database import BaseModel

class Pedido(BaseModel):
    __tablename__ = 'pedido'

    __table_args__ = (
        UniqueConstraint("sector_id", "Fecha"),
    )

    pedido_id: Mapped[int] = mapped_column(primary_key=True)
    Fecha: Mapped[date] = mapped_column(Date, nullable=False)
    usuario_id: Mapped[int] = mapped_column(ForeignKey('usuario.user_id'), nullable=False)
    sector_id: Mapped[int] = mapped_column(ForeignKey('sector.sector_id'), nullable=False)
    estado: Mapped[str] = mapped_column(String(50), nullable=False)
    fechaCreacion: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now())
    ultimaModificacion: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now(), onupdate=func.now())

    sector: Mapped["Sector"] = relationship("Sector", back_populates="pedidos")
    usuario: Mapped["Usuario"] = relationship("Usuario", back_populates="pedidos")
    solicitudes: Mapped[list["SolicitudComida"]] = relationship("SolicitudComida", back_populates="pedido")