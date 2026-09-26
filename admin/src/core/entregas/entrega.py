from datetime import datetime
from sqlalchemy import DateTime, String, func
from sqlalchemy.orm import Mapped, mapped_column
from src.core.database import BaseModel

class Entrega(BaseModel):
    __tablename__ = 'entrega'

    entrega_id: Mapped[int] = mapped_column(primary_key=True)
    fechahora: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now())
    fechaCreacion: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now())
    ultimaModificacion: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now(), onupdate=func.now())