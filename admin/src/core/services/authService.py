import bcrypt
from flask import current_app
from src.core.database import db
from src.core.modelos.users.user import Usuario
from src.core.modelos.users.rol import Rol, rol_permiso
from src.core.modelos.users.permiso import Permiso
from src.core.excepciones.excepciones import UnauthorizedError, NotFoundError
from sqlalchemy import select

class AuthService:

    @staticmethod
    def authenticate(email: str, password: str):
        """Autentica a un usuario verificando correo, estado de habilitación y contraseña."""
        info = select(Usuario).filter_by(email=email)
        user = db.session.scalar(info)

        # Verifica si el usuario existe
        if not user:
            raise UnauthorizedError("Credenciales inválidas.")                     

        # Verifica el estado del usuario
        AuthService.check_can_login(user)

        # Verificacion de la contraseña
        if not password or not bcrypt.checkpw(password.encode('utf-8'), user.contrasena.encode('utf-8')):
            raise UnauthorizedError("Credenciales inválidas.")

        return user

    @staticmethod
    def get_session_data(user: Usuario):
        """Prepara los datos esenciales del usuario para guardar en la sesión de Flask."""
        role_name = user.rol.nombre if user.rol else None

        permisos_lista = []
        if user.rol and user.rol.permisos:
            # Recorre la colección de permisos que tiene el rol asignado
            permisos_lista = [p.nombrePermiso for p in user.rol.permisos]

        return {
            "user_id": user.user_id,
            "email": user.email,
            "nombre_completo": user.nombreCompleto,
            "role": role_name,
            "permissions": permisos_lista,
            "sector": user.sector.nombre if user.sector else None,
            "sector_id": user.sector_id,
            
            #como no hay columna 'system_admin' en la bd, se evalua segun el rol que tenga el usuario
            "system_admin": True if user.rol and user.rol.nombre == "Administrador" else False      
        }

    @staticmethod
    def authenticate_with_google(email: str):
        """Autentica a un usuario mediante su correo validado por Google."""
        user = db.session.scalar(select(Usuario).filter_by(email=email))

        if not user:
            raise NotFoundError("El correo electrónico no se encuentra registrado en el sistema.")

        AuthService.check_can_login(user)

        return user

    @staticmethod
    def check_can_login(user: Usuario):
        """Chequeo de acceso compartido por login, Google y refresh: la cuenta debe estar habilitada."""
        if not user.habilitado:
            raise UnauthorizedError("La cuenta se encuentra deshabilitada.")

    @staticmethod
    def check_portal_access(user: Usuario):
        """Valida que la cuenta esté habilitada y que el usuario NO sea administrador para entrar al portal."""
        if not user.habilitado:
            raise UnauthorizedError("La cuenta se encuentra deshabilitada.")
        
        # Si el rol es Administrador, le denegamos el acceso al portal de Vue
        if user.rol and user.rol.nombre == "Administrador":
            raise UnauthorizedError("Los administradores no tienen permitido el acceso al portal.")