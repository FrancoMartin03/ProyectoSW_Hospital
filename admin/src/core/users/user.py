from datetime import datetime
from sqlalchemy import DateTime, String, func
from sqlalchemy.orm import Mapped, mapped_column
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
    
    fechaCreacion: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=func.now()
    )
    ultimaModificacion: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=func.now(), onupdate=func.now()
    )