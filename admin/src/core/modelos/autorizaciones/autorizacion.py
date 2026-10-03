from sqlalchemy import String, Table, Column, ForeignKey, Boolean, DateTime, func
from datetime import datetime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from src.core.database import BaseModel

class Autorizacion(BaseModel):
    __tablename__ = 'autorizacion'

    autorizacion_id: Mapped[int] = mapped_column(primary_key=True)
    resultado: Mapped[bool] = mapped_column(Boolean, nullable=False)
    fechahora: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now())
    solicitud_id: Mapped[int] = mapped_column(ForeignKey('solicitud_comida.solicitud_id'), nullable=False)
    usuario_id: Mapped[int] = mapped_column(ForeignKey('usuario.user_id'), nullable=False)

    solicitud: Mapped["SolicitudComida"] = relationship("SolicitudComida", back_populates="autorizaciones")
    usuario: Mapped["Usuario"] = relationship("Usuario", back_populates="autorizaciones")
    entregas: Mapped[list["Entrega"]] = relationship("Entrega", back_populates="autorizacion")
    pedidos: Mapped["Pedido"] = relationship("Pedido", back_populates="autorizacion")