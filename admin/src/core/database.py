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
    """acá podemos ir importando los modelos que vayamos creando para que se registren en la base de datos 
    y le ponemos este comentario #noqa: F401 para que no haya errores de importación no utilizados."""
    """Reset the database by dropping all tables and recreating them."""
    db.drop_all()
    db.create_all()