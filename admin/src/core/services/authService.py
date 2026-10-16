import base64
import bcrypt
import hashlib
import hmac
import json
import math
import re
import time
from flask import current_app
from src.core.database import db
from src.core.modelos.users.user import Usuario
from src.core.modelos.users.rol import Rol, rol_permiso
from src.core.modelos.users.permiso import Permiso
from sqlalchemy import select

class AuthService:

    @staticmethod
    def _decode_access_token(token: str) -> dict:
        """Verifica un JWT HS256 y devuelve sus claims."""
        secret = current_app.config.get("ACCESS_TOKEN_SECRET")
        if not isinstance(secret, str) or not secret:
            raise RuntimeError("La variable ACCESS_TOKEN_SECRET no está configurada.")

        try:
            header_segment, payload_segment, signature_segment = token.split(".")
            header = AuthService._decode_jwt_segment(header_segment)
            claims = AuthService._decode_jwt_segment(payload_segment)
            signature = AuthService._decode_base64url(signature_segment)
        except (ValueError, UnicodeDecodeError, json.JSONDecodeError):
            raise ValueError("Token de acceso inválido o expirado.") from None

        if header.get("alg") != "HS256":
            raise ValueError("Token de acceso inválido o expirado.")

        signing_input = f"{header_segment}.{payload_segment}".encode("ascii")
        expected_signature = hmac.new(
            secret.encode("utf-8"),
            signing_input,
            hashlib.sha256,
        ).digest()
        if not hmac.compare_digest(signature, expected_signature):
            raise ValueError("Token de acceso inválido o expirado.")

        now = time.time()
        expires_at = claims.get("exp")
        if (
            isinstance(expires_at, bool)
            or not isinstance(expires_at, (int, float))
            or (isinstance(expires_at, float) and not math.isfinite(expires_at))
            or expires_at <= now
        ):
            raise ValueError("Token de acceso inválido o expirado.")

        not_before = claims.get("nbf")
        if not_before is not None and (
            isinstance(not_before, bool)
            or not isinstance(not_before, (int, float))
            or (isinstance(not_before, float) and not math.isfinite(not_before))
            or not_before > now
        ):
            raise ValueError("Token de acceso inválido o expirado.")

        subject = claims.get("sub")
        if isinstance(subject, bool) or not isinstance(subject, (str, int)):
            raise ValueError("Token de acceso inválido o expirado.")
        try:
            user_id = int(subject)
        except (TypeError, ValueError):
            raise ValueError("Token de acceso inválido o expirado.") from None
        if user_id <= 0 or str(user_id) != str(subject):
            raise ValueError("Token de acceso inválido o expirado.")

        return {"user_id": user_id}

    @staticmethod
    def _decode_jwt_segment(segment: str) -> dict:
        decoded = AuthService._decode_base64url(segment)
        value = json.loads(decoded)
        if not isinstance(value, dict):
            raise ValueError("El segmento JWT debe contener un objeto JSON.")
        return value

    @staticmethod
    def _decode_base64url(segment: str) -> bytes:
        if not segment or re.fullmatch(r"[A-Za-z0-9_-]+", segment) is None:
            raise ValueError("El segmento JWT no es base64url válido.")
        return base64.b64decode(
            segment + "=" * (-len(segment) % 4),
            altchars=b"-_",
            validate=True,
        )

    @staticmethod
    def get_user_from_access_token(token: str) -> Usuario:
        """Valida el token y recupera el usuario activo asociado."""
        claims = AuthService._decode_access_token(token)
        user = db.session.get(Usuario, claims["user_id"])
        if user is None or not user.habilitado:
            raise ValueError("Token de acceso inválido o expirado.")
        return user

    @staticmethod
    def authenticate(email: str, password: str):
        """Autentica a un usuario verificando correo, estado de habilitación y contraseña."""
        info = select(Usuario).filter_by(email=email)
        user = db.session.scalar(info)

        # Verifica si el usuario existe
        if not user:
            raise ValueError("Credenciales inválidas.")                     

        # Verifica el estado del usuario
        if not user.habilitado:
            raise ValueError("La cuenta se encuentra deshabilitada.")

        # Verificacion de la contraseña
        if not password or not bcrypt.checkpw(password.encode('utf-8'), user.contrasena.encode('utf-8')):
            raise ValueError("Credenciales inválidas.")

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
            
            #como no hay columna 'system_admin' en la bd, se evalua segun el rol que tenga el usuario
            "system_admin": True if user.rol and user.rol.nombre == "Administrador" else False      
        }