from sqlalchemy import String, Table, Column, ForeignKey, Boolean, DateTime, func
from datetime import datetime
from typing import TYPE_CHECKING
from sqlalchemy.orm import Mapped, mapped_column, relationship
from src.core.database import BaseModel

if TYPE_CHECKING:
    from src.core.modelos.entregas.entrega import Entrega
    from src.core.modelos.pedidos.pedido import Pedido
    from src.core.modelos.solicitudes.solicitudComida import SolicitudComida
    from src.core.modelos.users.user import Usuario

class Autorizacion(BaseModel):
    __tablename__ = 'autorizacion'

    autorizacion_id: Mapped[int] = mapped_column(primary_key=True)
    resultado: Mapped[bool] = mapped_column(Boolean, nullable=False)
    fechahora: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now(), nullable=False)
    usuario_id: Mapped[int] = mapped_column(ForeignKey('usuario.user_id'), nullable=False)
    pedido_id: Mapped[int] = mapped_column(ForeignKey('pedido.pedido_id'), nullable=False, unique=True)


    solicitudes: Mapped[list["SolicitudComida"]] = relationship("SolicitudComida", back_populates="autorizacion")
    usuario: Mapped["Usuario"] = relationship("Usuario", back_populates="autorizaciones")
    entregas: Mapped[list["Entrega"]] = relationship("Entrega", back_populates="autorizacion")
    pedido: Mapped["Pedido"] = relationship("Pedido", back_populates="autorizacion") # Esto es 1 a 1
