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
    from src.core.users.user import Usuario #noqa:F401
    """Reset the database by dropping all tables and recreating them."""
    # Usamos el contexto de Flask actual para crear las tablas con SQLAlchemy
    from src.web import create_app
    app = create_app()
    with app.app_context():
        # Con la extensión lite, creamos las tablas vinculadas a la base de datos configurada
        BaseModel.metadata.drop_all(db.engines["default"])
        BaseModel.metadata.create_all(db.engines["default"])