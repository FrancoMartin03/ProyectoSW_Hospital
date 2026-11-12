"""Configuración de la aplicación según el entorno (development, production, testing).

Los valores se leen de os.environ en el momento en que se importa este módulo.
main.py carga el archivo .env antes de importar la app para que estén disponibles.
"""
from datetime import timedelta
import os

#conversion xq las variables de entorno siempre son strings, y algunas config necesitan int o list
def _env_int(nombre: str, por_defecto: int) -> int:
    """Devuelve una variable de entorno como entero, o el valor por defecto si no está definida."""
    valor = os.environ.get(nombre, "").strip()
    return int(valor) if valor else por_defecto

# convierte "http://localhost:5173, https://portal.com" en ["http://localhost:5173", "https://portal.com"]
def _env_list(nombre: str) -> list[str]:
    """Devuelve una variable de entorno separada por comas como lista, sin elementos vacíos."""
    return [item.strip() for item in os.environ.get(nombre, "").split(",") if item.strip()]


class Config:
    """Configuración base compartida por todos los entornos."""

    SECRET_KEY = os.environ.get("SECRET_KEY")
    TESTING = False
    SESSION_TYPE = "filesystem"
    SESSION_PERMANENT = False  # cada vez que se baje la app, se cierra la sesión
    SESSION_FILE_DIR = os.path.join(os.getcwd(), "flask_session")

    # Token de acceso para el portal (Etapa 2)
    ACCESS_TOKEN_SECRET = os.environ.get("ACCESS_TOKEN_SECRET")
    ACCESS_TOKEN_EXPIRES_MINUTES = _env_int("ACCESS_TOKEN_EXPIRES_MINUTES", 720)
    GOOGLE_CLIENT_ID = os.environ.get("GOOGLE_CLIENT_ID")
    GOOGLE_CLIENT_SECRET = os.environ.get("GOOGLE_CLIENT_SECRET")
    CORS_ORIGINS = _env_list("CORS_ORIGINS") #Desde qué dominios el portal Vue puede llamar a la API
    APP_TIMEZONE = os.environ.get("APP_TIMEZONE", "America/Argentina/Buenos_Aires")

    # Modo mantenimiento (se mudará a la base de datos en una tarea posterior)
    MAINTENANCE_MODE = False
    MAINTENANCE_MESSAGE = (
        "El sistema se encuentra en mantenimiento programado. Por favor, intente más tarde."
    )

    # Variables de entorno sin las cuales la aplicación no debe arrancar
    REQUIRED_ENV = ("SECRET_KEY", "ACCESS_TOKEN_SECRET")


class DevelopmentConfig(Config):
    """Configuración para desarrollo local, con PostgreSQL definido por variables DB_*."""

    TESTING = True  # se mantiene el valor que ya tenía el proyecto
    DB_USER = os.environ.get("DB_USER")
    DB_PASSWORD = os.environ.get("DB_PASSWORD")
    DB_HOST = os.environ.get("DB_HOST", "localhost")
    DB_PORT = os.environ.get("DB_PORT", "5432")
    DB_NAME = os.environ.get("DB_NAME")
    SQLALCHEMY_ENGINES = {
        "default": f"postgresql+psycopg://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    }
    REQUIRED_ENV = Config.REQUIRED_ENV + ("DB_USER", "DB_PASSWORD", "DB_NAME")


class ProductionConfig(Config):
    """Configuración para el servidor de la cátedra, con la base definida por DATABASE_URL."""

    SQLALCHEMY_ENGINES = {"default": os.environ.get("DATABASE_URL")}
    REQUIRED_ENV = Config.REQUIRED_ENV + ("DATABASE_URL",)


class TestingConfig(Config):
    """Configuración para pruebas automatizadas."""

    TESTING = True
    REQUIRED_ENV = ()

# Diccionario que mapea el nombre del entorno a la clase de configuración correspondiente.
config = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "testing": TestingConfig,
}
