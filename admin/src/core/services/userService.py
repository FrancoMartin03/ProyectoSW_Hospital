from src.core.database import db
from src.core.modelos.users.user import Usuario
from werkzeug.security import generate_password_hash
from sqlalchemy import or_

class UserService:

    @staticmethod
    def get_paginated_users(page=1, per_page=25, filters=None):
        """Obtiene usuarios aplicando filtros combinados y paginación (máx 25)."""

    @staticmethod
    def get_user_by_id(user_id):
        """Busca un usuario por su ID."""
        return db.session.get(Usuario, user_id)

    @staticmethod
    def create_user(form_data):
        """Crea un usuario validando reglas de negocio, unicidad y hashes."""

        #obtiene un DTO y arma la entidad

        # hashea la contraseña
        # hashed_password = generate_password_hash(password)

        # instancia el objeto de la entidad

        #db.session.add(new_user)
        #db.session.commit()
        #retorna DTO con info que puede ser util
        #return new_user

    @staticmethod
    def update_user(user_id, form_data):
        """Actualiza un usuario existente aplicando validaciones."""

    @staticmethod
    def toggle_user_status(user_id):
        """Bloquea o desbloquea un usuario."""

    @staticmethod
    def delete_user(user_id):
        """Elimina al usuario validando que no tenga dependencias operativas."""

        #db.session.delete(user)
        #db.session.commit()

    @staticmethod
    def get_active_sectors():
        """Método auxiliar para poblar los selectores de sectores activos en las vistas."""
