from datetime import time
from sqlalchemy import String, Boolean, Time
from sqlalchemy.orm import Mapped, mapped_column
from src.core.database import BaseModel

class SystemConfiguration(BaseModel):
    __tablename__ = "system_configuration"

    id: Mapped[int] = mapped_column(primary_key=True)
    maintenance_mode: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    maintenance_message: Mapped[str] = mapped_column(String(255), default="El sistema se encuentra en mantenimiento programado.", nullable=False)
    horario_corte: Mapped[time] = mapped_column(Time, default=time(18, 0), nullable=False)