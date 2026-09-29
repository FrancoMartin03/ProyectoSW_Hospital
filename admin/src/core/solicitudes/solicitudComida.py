from sqlalchemy import String, Table, Column, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from src.core.database import BaseModel

class SolicitudComida(BaseModel):
    __tablename__ = 'solicitud_comida'

    solicitud_id: Mapped[int] = mapped_column(primary_key=True)
    condicion: Mapped[str] = mapped_column(String(100), nullable=False)
    pedido_id: Mapped[int] = mapped_column(ForeignKey('pedido.pedido_id'), nullable=False)
    pedido: Mapped["Pedido"] = relationship("Pedido", back_populates="solicitudes")
    persona_dni: Mapped[str] = mapped_column(String(20), ForeignKey('persona.dni'), nullable=False)
    persona: Mapped["Persona"] = relationship("Persona", back_populates="solicitudes")
    menu_id: Mapped[int] = mapped_column(ForeignKey('menu.menu_id'), nullable=False)
    menu: Mapped["Menu"] = relationship("Menu", back_populates="solicitudes")
    autorizaciones: Mapped[list["Autorizacion"]] = relationship("Autorizacion", back_populates="solicitud")