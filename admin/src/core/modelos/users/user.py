from datetime import datetime
from sqlalchemy import DateTime, String, func, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from src.core.database import BaseModel

class Usuario(BaseModel):
    __tablename__ = 'usuario'

    user_id: Mapped[int] = mapped_column(primary_key=True)
    dni: Mapped[str] = mapped_column(String(20), unique=True, nullable=False)
    nombreUsuario: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    nombreCompleto: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    contrasena: Mapped[str] = mapped_column(String(255), nullable=False)
    habilitado: Mapped[bool] = mapped_column(default=True)
    rol_id: Mapped[int] = mapped_column(ForeignKey('rol.rol_id'), nullable=False)
    sector_id: Mapped[int | None] = mapped_column(ForeignKey('sector.sector_id'), nullable=True)

    rol: Mapped["Rol"] = relationship("Rol", back_populates="usuarios")
    sector: Mapped["Sector"] = relationship("Sector", back_populates="usuarios")
    pedidos: Mapped[list["Pedido"]] = relationship("Pedido", back_populates="usuario", foreign_keys="Pedido.usuario_id")
    autorizaciones: Mapped[list["Autorizacion"]] = relationship("Autorizacion", back_populates="usuario")
    entregas: Mapped[list["Entrega"]] = relationship("Entrega", back_populates="usuario")
    menus: Mapped[list["Menu"]] = relationship("Menu", back_populates="usuario")
    
    fechaCreacion: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=func.now()
    )
    ultimaModificacion: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=func.now(), onupdate=func.now()
    )
    