from datetime import time
from sqlalchemy import String, Boolean, Integer, Time
from sqlalchemy.orm import Mapped, mapped_column
from src.core.database import BaseModel

class SystemConfiguration(BaseModel):
    __tablename__ = "system_configuration"

    id: Mapped[int] = mapped_column(primary_key=True)
    maintenance_mode: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    maintenance_message: Mapped[str] = mapped_column(String(255), default="El sistema se encuentra en mantenimiento programado.", nullable=False)
    horario_corte: Mapped[time] = mapped_column(Time, default=time(18, 0), nullable=False)
    per_page: Mapped[int] = mapped_column(Integer, default=10, nullable=False)
    # Horarios de cada comida; si "hasta" es menor que "desde", la comida cruza la medianoche
    desayuno_desde: Mapped[time] = mapped_column(Time, default=time(5, 0), nullable=False)
    desayuno_hasta: Mapped[time] = mapped_column(Time, default=time(11, 0), nullable=False)
    almuerzo_desde: Mapped[time] = mapped_column(Time, default=time(11, 0), nullable=False)
    almuerzo_hasta: Mapped[time] = mapped_column(Time, default=time(15, 0), nullable=False)
    merienda_desde: Mapped[time] = mapped_column(Time, default=time(15, 0), nullable=False)
    merienda_hasta: Mapped[time] = mapped_column(Time, default=time(19, 0), nullable=False)
    cena_desde: Mapped[time] = mapped_column(Time, default=time(19, 0), nullable=False)
    cena_hasta: Mapped[time] = mapped_column(Time, default=time(5, 0), nullable=False)