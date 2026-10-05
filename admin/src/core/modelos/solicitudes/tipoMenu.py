from sqlalchemy import String, Table, Column, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from src.core.database import BaseModel

class TipoMenu(BaseModel):
    __tablename__ = 'tipo_menu'

    tipo_menu_id: Mapped[int] = mapped_column(primary_key=True)
    tipo: Mapped[str] = mapped_column(String(50), nullable=False)
    
    menus: Mapped[list["Menu"]] = relationship("Menu", back_populates="tipoMenu")
    personas: Mapped[list["Persona"]] = relationship("Persona", back_populates="tipoMenu")
    solicitudes: Mapped[list["SolicitudComida"]] = relationship("SolicitudComida", back_populates="tipoMenu")