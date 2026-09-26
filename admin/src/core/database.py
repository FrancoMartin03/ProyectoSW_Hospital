from flask_sqlalchemy_lite import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase

db = SQLAlchemy()

def init_app(app):
    db.init_app(app)
    return db

class BaseModel(DeclarativeBase):
    """Base model class for all models."""
    __abstract__ = True

def reset_db():
    """Aca poner las tablas que vamos creando, para que se registren y se sepa que existen
    asi no hay errores al ejecutar el reset_db()"""
    from src.core.users.user import Usuario 
    from src.core.users.rol import Rol
    from src.core.users.permiso import Permiso
    from src.core.sectores.sector import Sector
    from src.core.pedidos.pedido import Pedido
    from src.core.cuotas.cuota import Cuota
    from src.core.autorizaciones.autorizacion import Autorizacion
    from src.core.entregas.entrega import Entrega
    from src.core.personas.persona import Persona
    from src.core.personas.tipoPersona import TipoPersona
    from src.core.solicitudes.solicitudComida import SolicitudComida
    from src.core.solicitudes.menu import Menu
    from src.core.solicitudes.tipoMenu import TipoMenu
    #falta agregar relaciones

    """Reset the database by dropping all tables and recreating them."""
    # Usamos el contexto de Flask actual para crear las tablas con SQLAlchemy
    from src.web import create_app
    app = create_app()
    with app.app_context():
        # Con la extensión lite, creamos las tablas vinculadas a la base de datos configurada
        BaseModel.metadata.drop_all(db.engines["default"])
        BaseModel.metadata.create_all(db.engines["default"])