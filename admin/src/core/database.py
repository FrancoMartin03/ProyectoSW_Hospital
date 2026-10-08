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
    from src.core.modelos.users.user import Usuario 
    from src.core.modelos.users.rol import Rol
    from src.core.modelos.users.permiso import Permiso
    from src.core.modelos.sectores.sector import Sector
    from src.core.modelos.pedidos.pedido import Pedido
    from src.core.modelos.cuotas.cuota import Cuota
    from src.core.modelos.autorizaciones.autorizacion import Autorizacion
    from src.core.modelos.entregas.entrega import Entrega
    from src.core.modelos.personas.persona import Persona
    from src.core.modelos.personas.tipoPersona import TipoPersona
    from src.core.modelos.solicitudes.solicitudComida import SolicitudComida
    from src.core.modelos.solicitudes.menu import Menu
    from src.core.modelos.solicitudes.tipoMenu import TipoMenu

def reset_db():
    """Drop and recreate every application table."""
    load_models()
    """Reset the database by dropping all tables and recreating them."""
    # Usamos el contexto de Flask actual para crear las tablas con SQLAlchemy
    from src.web import create_app
    app = create_app()
    with app.app_context():
        # Con la extensión lite, creamos las tablas vinculadas a la base de datos configurada
        engine = db.engines["default"]
        with engine.begin() as connection:
            for table in reversed(BaseModel.metadata.sorted_tables):
                connection.execute(text(f'DROP TABLE IF EXISTS "{table.name}" CASCADE'))

        BaseModel.metadata.create_all(engine)
