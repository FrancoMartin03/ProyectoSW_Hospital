from sqlalchemy import String, Table, Column, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from src.core.database import BaseModel

class SolicitudComida(BaseModel):
    __tablename__ = 'solicitud_comida'

    solicitud_id: Mapped[int] = mapped_column(primary_key=True)
    condicion: Mapped[str] = mapped_column(String(100), nullable=False)