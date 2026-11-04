from sqlalchemy import Boolean, String, Table, Column, ForeignKey, Enum, UniqueConstraint
from typing import TYPE_CHECKING
from sqlalchemy.orm import Mapped, mapped_column, relationship
from src.core.database import BaseModel
from src.core.enums.solicitud_enum import CondicionSolicitud, EstadoSolicitud

if TYPE_CHECKING:
    from src.core.modelos.autorizaciones.autorizacion import Autorizacion
    from src.core.modelos.pedidos.pedido import Pedido
    from src.core.modelos.personas.persona import Persona
    from src.core.modelos.solicitudes.menu import Menu
    from src.core.modelos.solicitudes.tipoMenu import TipoMenu

class SolicitudComida(BaseModel):
    __tablename__ = 'solicitud_comida'

    solicitud_id: Mapped[int] = mapped_column(primary_key=True)
    pedido_id: Mapped[int] = mapped_column(ForeignKey('pedido.pedido_id'), nullable=False)
    persona_dni: Mapped[str] = mapped_column(String(20), ForeignKey('persona.dni'), nullable=False)
    menu_id: Mapped[int] = mapped_column(ForeignKey('menu.menu_id'), nullable=False)
    tipoMenu_id: Mapped[int] = mapped_column(ForeignKey('tipo_menu.tipo_menu_id'), nullable=False)
    autorizacion_id: Mapped[int] = mapped_column(ForeignKey('autorizacion.autorizacion_id'), nullable=True) # Puede ser nullable porque puede estar pendiente de autorización, pero si se autoriza, debe tener un valor.
    
    #atributos propios
    # Sin default: con un default, el ORM reemplaza condicion=None por REGULAR al insertar.
    # None es válido (almuerzos de residentes); los pedidos comunes siempre la pasan explícita.
    condicion: Mapped[CondicionSolicitud | None] = mapped_column(Enum(CondicionSolicitud), nullable=True)
    estado: Mapped[EstadoSolicitud] = mapped_column(Enum(EstadoSolicitud), nullable=False, default=EstadoSolicitud.PENDIENTE)  # agrego el enum para que se pueda filtrar en resumenes
    

    autorizacion: Mapped["Autorizacion"] = relationship("Autorizacion", back_populates="solicitudes")
    pedido: Mapped["Pedido"] = relationship("Pedido", back_populates="solicitudes")
    persona: Mapped["Persona"] = relationship("Persona", back_populates="solicitudes")
    menu: Mapped["Menu"] = relationship("Menu", back_populates="solicitudes")
    tipoMenu: Mapped["TipoMenu"] = relationship("TipoMenu", back_populates="solicitudes")


    # Definimos una restricción única para evitar duplicados en la combinación de pedido_id, persona_dni y menu_id
    # Ejemplo, que una persona no pueda tener dos almuerzos en el mismo pedido (sí un almuerzo y una merienda).
    __table_args__ = (
        UniqueConstraint("pedido_id", "persona_dni", "menu_id"),
    )
