from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column
from src.core.database import BaseModel

class Permiso(BaseModel):
    __tablename__ = 'permiso'

    permiso_id: Mapped[int] = mapped_column(primary_key=True)
    nombrePermiso: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)