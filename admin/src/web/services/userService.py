from src.core.database import db
from src.core.users import Usuario  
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
        dni = form_data.get('dni')
        email = form_data.get('email')
        nombre_usuario = form_data.get('nombreUsuario')
        password = form_data.get('contrasena')
        rol = form_data.get('rol')
        sector_id = form_data.get('sector_id')

        # 1. Regla de negocio: Validar unicidad
        if Usuario.query.filter_by(email=email).first():
            raise ValueError("El correo electrónico ya se encuentra registrado.")
        if Usuario.query.filter_by(dni=dni).first():
            raise ValueError("El DNI ya se encuentra registrado.")
        if Usuario.query.filter_by(nombreUsuario=nombre_usuario).first():
            raise ValueError("El nombre de usuario ya está en uso.")

        # 2. Regla de negocio: Validación del Sector según el Rol
        if rol == 'Jefe de Servicio' and not sector_id:
            raise ValueError("El rol 'Jefe de Servicio' requiere obligatoriamente un sector asociado.")

        # 3. Seguridad: Hashear la contraseña
        hashed_password = generate_password_hash(password)

        # 4. Creación del objeto e inserción en la base de datos
        new_user = Usuario(
            dni=dni,
            nombreUsuario=nombre_usuario,
            nombreCompleto=form_data.get('nombreCompleto'),
            email=email,
            contrasena=hashed_password,
            habilitado=True
            # Asignar rol y sector según tu modelo de datos relacional
        )

        db.session.add(new_user)
        db.session.commit()
        return new_user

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