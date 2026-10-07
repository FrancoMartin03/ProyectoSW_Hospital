from sqlalchemy import String, Table, Column, ForeignKey, Enum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from src.core.database import BaseModel
from src.core.enums.tipoComida_enum import TipoComida

class Menu(BaseModel):
    __tablename__ = 'menu'

    menu_id: Mapped[int] = mapped_column(primary_key=True)
    tipoMenu_id: Mapped[int] = mapped_column(ForeignKey('tipo_menu.tipo_menu_id'), nullable=False)
    tipoComida: Mapped[TipoComida] = mapped_column(Enum(TipoComida), nullable=False)
    
    tipoMenu: Mapped["TipoMenu"] = relationship("TipoMenu", back_populates="menus")
    solicitudes: Mapped[list["SolicitudComida"]] = relationship("SolicitudComida", back_populates="menu")

    usuario_id: Mapped[int] = mapped_column(ForeignKey('usuario.user_id'), nullable=False)
    usuario: Mapped["Usuario"] = relationship("Usuario", back_populates="menus")