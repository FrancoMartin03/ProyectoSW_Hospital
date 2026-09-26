from datetime import datetime
from sqlalchemy import DateTime, String, func
from sqlalchemy.orm import Mapped, mapped_column
from src.core.database import BaseModel

class Pedido(BaseModel):
    __tablename__ = 'pedido'

    pedido_id: Mapped[int] = mapped_column(primary_key=True)
    Fecha: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now())
    estado: Mapped[str] = mapped_column(String(50), nullable=False)
    fechaCreacion: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now())
    ultimaModificacion: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now(), onupdate=func.now())