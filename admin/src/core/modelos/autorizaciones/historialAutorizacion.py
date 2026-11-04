"""Registro de cada cambio de estado de una solicitud por autorización, corrección, rechazo o residentes."""
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, Enum, ForeignKey, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.core.database import BaseModel
from src.core.enums.solicitud_enum import EstadoSolicitud

if TYPE_CHECKING:
    from src.core.modelos.pedidos.pedido import Pedido
    from src.core.modelos.solicitudes.solicitudComida import SolicitudComida
    from src.core.modelos.users.user import Usuario


class HistorialAutorizacion(BaseModel):
    """Cambio de estado de una solicitud, con el usuario y el momento en que se hizo."""

    __tablename__ = "historial_autorizacion"

    historial_id: Mapped[int] = mapped_column(primary_key=True)
    solicitud_id: Mapped[int] = mapped_column(
        ForeignKey("solicitud_comida.solicitud_id", ondelete="CASCADE"), nullable=False
    )
    pedido_id: Mapped[int] = mapped_column(ForeignKey("pedido.pedido_id"), nullable=False)
    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuario.user_id"), nullable=False)
    # AUTORIZACION, CORRECCION, RECHAZO o RESIDENTES
    operacion: Mapped[str] = mapped_column(String(20), nullable=False)
    estado_anterior: Mapped[EstadoSolicitud] = mapped_column(Enum(EstadoSolicitud), nullable=False)
    estado_nuevo: Mapped[EstadoSolicitud] = mapped_column(Enum(EstadoSolicitud), nullable=False)
    fechahora: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=func.now(), server_default=func.now()
    )

    solicitud: Mapped["SolicitudComida"] = relationship("SolicitudComida")
    pedido: Mapped["Pedido"] = relationship("Pedido")
    usuario: Mapped["Usuario"] = relationship("Usuario")
