from typing import TYPE_CHECKING
from sqlalchemy.orm import Mapped, mapped_column, relationship
from src.core.database import BaseModel
from src.core.enums.tipoMenu_enum import TipoMenuEnum
from sqlalchemy.types import Enum

if TYPE_CHECKING:
    from src.core.modelos.personas.persona import Persona
    from src.core.modelos.solicitudes.menu import Menu
    from src.core.modelos.solicitudes.solicitudComida import SolicitudComida

class TipoMenu(BaseModel):
    __tablename__ = 'tipo_menu'

    tipo_menu_id: Mapped[int] = mapped_column(primary_key=True)
    tipo: Mapped[TipoMenuEnum] = mapped_column(Enum(TipoMenuEnum), nullable=False, unique=True)
    
    menus: Mapped[list["Menu"]] = relationship("Menu", back_populates="tipoMenu")
    personas: Mapped[list["Persona"]] = relationship("Persona", back_populates="tipoMenu")
    solicitudes: Mapped[list["SolicitudComida"]] = relationship("SolicitudComida", back_populates="tipoMenu")

    @property
    def nombre(self) -> str:
        """Devuelve el valor en texto del enum para mostrarlo en la interfaz."""
        return self.tipo.value if hasattr(self.tipo, 'value') else str(self.tipo)