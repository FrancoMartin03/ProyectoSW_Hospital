from flask_sqlalchemy_lite import SQLAlchemy
from sqlalchemy import text
from sqlalchemy.orm import DeclarativeBase

db = SQLAlchemy()

def init_app(app):
    db.init_app(app)
    return db

class BaseModel(DeclarativeBase):
    """Base model class for all models."""
    __abstract__ = True

def load_models():
    """Import all mapped models so SQLAlchemy can resolve string relationships."""
    from core.modelos.users.user import Usuario 
    from core.modelos.users.rol import Rol
    from core.modelos.users.permiso import Permiso
    from core.modelos.sectores.sector import Sector
    from core.modelos.pedidos.pedido import Pedido
    from core.modelos.cuotas.cuota import Cuota
    from core.modelos.autorizaciones.autorizacion import Autorizacion
    from core.modelos.entregas.entrega import Entrega
    from core.modelos.personas.persona import Persona
    from core.modelos.personas.tipoPersona import TipoPersona
    from core.modelos.solicitudes.solicitudComida import SolicitudComida
    from core.modelos.solicitudes.menu import Menu
    from core.modelos.solicitudes.tipoMenu import TipoMenu
    from core.modelos.autorizaciones.historialAutorizacion import HistorialAutorizacion
    from core.auth.revoked_token import RevokedToken

def reset_db():
    """Drop and recreate every application table."""
    load_models()
    """Drop and recreate every application table using the current app."""
    engine = db.engines["default"]
    with engine.begin() as connection:
        for table in reversed(BaseModel.metadata.sorted_tables):
            connection.execute(text(f'DROP TABLE IF EXISTS "{table.name}" CASCADE'))

    BaseModel.metadata.create_all(engine)
