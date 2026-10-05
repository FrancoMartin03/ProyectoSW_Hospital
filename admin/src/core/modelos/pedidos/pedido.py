from datetime import date, datetime
from typing import TYPE_CHECKING
from sqlalchemy import Date, DateTime, ForeignKey, String, UniqueConstraint, func, Enum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from src.core.database import BaseModel
from src.core.enums.pedido_enum import EstadoPedido

if TYPE_CHECKING:
    from src.core.modelos.autorizaciones.autorizacion import Autorizacion
    from src.core.modelos.sectores.sector import Sector
    from src.core.modelos.solicitudes.solicitudComida import SolicitudComida
    from src.core.modelos.users.user import Usuario

class Pedido(BaseModel):
    __tablename__ = 'pedido'

    __table_args__ = (
        UniqueConstraint("sector_id", "Fecha"), 
    )

    pedido_id: Mapped[int] = mapped_column(primary_key=True)
    Fecha: Mapped[date] = mapped_column(Date, nullable=False)
    usuario_id: Mapped[int] = mapped_column(ForeignKey('usuario.user_id'), nullable=False)
    sector_id: Mapped[int] = mapped_column(ForeignKey('sector.sector_id'), nullable=False)
    estado: Mapped[EstadoPedido] = mapped_column(Enum(EstadoPedido), nullable=False, default=EstadoPedido.CONFIRMADO)
    fechaCreacion: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now())
    ultimaModificacion: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now(), onupdate=func.now())

    autorizacion: Mapped["Autorizacion"] = relationship("Autorizacion", back_populates="pedido", uselist=False)
    sector: Mapped["Sector"] = relationship("Sector", back_populates="pedidos")
    usuario: Mapped["Usuario"] = relationship("Usuario", back_populates="pedidos")
    solicitudes: Mapped[list["SolicitudComida"]] = relationship("SolicitudComida", back_populates="pedido")
