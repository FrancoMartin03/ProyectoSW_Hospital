from datetime import datetime
from sqlalchemy import DateTime, String
from sqlalchemy.orm import Mapped, mapped_column
from src.core.database import BaseModel


# tabla donde se guardan los tokens revocados.
class RevokedToken(BaseModel):
    __tablename__ = "revoked_tokens"

    jti : Mapped[str] = mapped_column(String(32), primary_key=True) 
    expires_at : Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


#podriamos crear una funcion que pasado cierto tiempo de expiracion de los tokens revocados, 
# los elimine de la tabla para no tenerla llena de tokens que ya expiraron.