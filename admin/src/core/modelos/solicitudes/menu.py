from typing import TYPE_CHECKING
from sqlalchemy import String, Table, Column, ForeignKey, Enum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from core.database import BaseModel
from core.enums.tipoComida_enum import TipoComida

if TYPE_CHECKING:
    from core.modelos.solicitudes.solicitudComida import SolicitudComida
    from core.modelos.solicitudes.tipoMenu import TipoMenu
    from core.modelos.users.user import Usuario

class Menu(BaseModel):
    __tablename__ = 'menu'

    menu_id: Mapped[int] = mapped_column(primary_key=True)
    tipoMenu_id: Mapped[int] = mapped_column(ForeignKey('tipo_menu.tipo_menu_id'), nullable=False)
    tipoComida: Mapped[TipoComida] = mapped_column(Enum(TipoComida), nullable=False)
    
    tipoMenu: Mapped["TipoMenu"] = relationship("TipoMenu", back_populates="menus")
    solicitudes: Mapped[list["SolicitudComida"]] = relationship("SolicitudComida", back_populates="menu")

    usuario_id: Mapped[int] = mapped_column(ForeignKey('usuario.user_id'), nullable=False)
    usuario: Mapped["Usuario"] = relationship("Usuario", back_populates="menus")