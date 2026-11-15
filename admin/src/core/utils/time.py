"""Fecha y hora de la aplicación según su zona horaria, independiente de la del servidor."""
import os
from datetime import date, datetime
from zoneinfo import ZoneInfo

ZONA_APP = ZoneInfo(os.environ.get("APP_TIMEZONE", "America/Argentina/Buenos_Aires"))


def now_local() -> datetime:
    """Devuelve la fecha y hora actual con la zona horaria de la aplicación."""
    return datetime.now(ZONA_APP)


def today_local() -> date:
    """Devuelve la fecha de hoy según la zona horaria de la aplicación."""
    return now_local().date()
