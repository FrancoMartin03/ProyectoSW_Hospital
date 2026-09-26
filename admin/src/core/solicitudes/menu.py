from sqlalchemy import String, Table, Column, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from src.core.database import BaseModel

class Menu(BaseModel):
    __tablename__ = 'menu'

    menu_id: Mapped[int] = mapped_column(primary_key=True)
    tipoComida: Mapped[str] = mapped_column(String(50), nullable=False)