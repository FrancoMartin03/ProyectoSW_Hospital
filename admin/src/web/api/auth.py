from datetime import datetime, timezone
from http import HTTPStatus
from src.core.services.authService import AuthService
from flask import Blueprint, jsonify, g, request, current_app
from google.oauth2 import id_token
from google.auth.transport import requests as google_requests
from google.auth.exceptions import GoogleAuthError

import jwt

from src.core.auth import revoke_token, is_token_revoked, get_user_by_id
from .decorators import token_required
from .tokens import create_access_token, create_refresh_token, decode_refresh_token
from src.core.excepciones.excepciones import ValidationError, UnauthorizedError, ForbiddenError
from src.web.handlers.api_errors import registrar_errores_api

auth_api_bp = Blueprint("auth_api", __name__, url_prefix="/api/auth")
registrar_errores_api(auth_api_bp)

def user_to_dict(user):
    """Convierte un objeto de usuario en un diccionario para la respuesta JSON."""
    return {
        "id": user.user_id,
        "nombreCompleto": user.nombreCompleto,
        "role": user.rol.nombre if user.rol else "Sin Rol",
        "email": user.email,
        "sector": user.sector.nombre if user.sector else "Sin asignar",
        "sector_id": user.sector_id,
        "permisos": [p.nombrePermiso for p in user.rol.permisos] if user.rol and user.rol.permisos else []
    }

def session_response(user):
    """Respuesta común de login, Google y refresh: token de acceso, refresh token y usuario."""
    token, expires_at = create_access_token(user)
    refresh_token, _ = create_refresh_token(user)
    return jsonify(
        access_token=token,
        refresh_token=refresh_token,
        token_type="Bearer",
        expires_at=expires_at.isoformat(),
        user=user_to_dict(user)
    ), HTTPStatus.OK

def token_expiration(payload):
    """Fecha de vencimiento (exp) del payload como datetime UTC."""
    return datetime.fromtimestamp(payload["exp"], timezone.utc)

@auth_api_bp.post("/login")
def login():
    data = request.get_json(silent=True) or {}
    email = data.get("email")
    password = data.get("password")

    if not isinstance(email, str) or not isinstance(password, str) \
            or not email.strip() or not password:
        raise ValidationError("Email y contraseña son requeridos.")

    # el manejador global intercepta las excepciones de dominio automáticamente
    user = AuthService.authenticate(email.strip(), password)
    AuthService.check_portal_access(user)   #checkea que el usuario pueda entrar al portal (no sea admin y esté habilitado)
    return session_response(user)


@auth_api_bp.post("/google")
def google_login():
    """Endpoint operativo para la autenticación con Google desde Vue (Ampliación Etapa 2)."""
    data = request.get_json(silent=True) or {}
    token_id = data.get("token") or data.get("credential")

    if not token_id:
        raise ValidationError("El token de Google es requerido.")

    # Validación del ID Token de Google (firma, emisor, expiración y audiencia)
    client_id = current_app.config.get("GOOGLE_CLIENT_ID")
    try:
        idinfo = id_token.verify_oauth2_token(token_id, google_requests.Request(), client_id)
    except (ValueError, GoogleAuthError) as exc:
        raise UnauthorizedError("No autorizado: token de Google inválido o vencido.") from exc

    email = idinfo.get("email")
    if not email:
        raise UnauthorizedError("No se pudo obtener el correo electrónico de Google.")

    # Se delega al servicio de autenticación la verificación del usuario en la base de datos
    user = AuthService.authenticate_with_google(email)
    AuthService.check_portal_access(user)
    
    # Se generan los tokens JWT (acceso y refresh) para el usuario autenticado
    return session_response(user)


@auth_api_bp.post("/refresh")
def refresh():
    """Canjea un refresh token válido por un par nuevo y revoca el usado (rotación)."""
    data = request.get_json(silent=True) or {}
    refresh_token = data.get("refresh_token")
    if not isinstance(refresh_token, str) or not refresh_token:
        raise ValidationError("El refresh token es requerido.")

    try:
        payload = decode_refresh_token(refresh_token)
    except jwt.ExpiredSignatureError:
        raise UnauthorizedError("Refresh token expirado.")
    except jwt.InvalidTokenError:
        raise UnauthorizedError("Refresh token inválido.")
    if is_token_revoked(payload):
        raise UnauthorizedError("Refresh token revocado.")

    user = get_user_by_id(payload["sub"])
    if not user:
        raise UnauthorizedError("Refresh token inválido.")
    try:
        AuthService.check_can_login(user)
    except UnauthorizedError as e:
        raise ForbiddenError(e.mensaje)

    # Si otro refresh con el mismo token ganó la carrera, el insert falla y no se emite otro par
    if not revoke_token(payload["jti"], token_expiration(payload)):
        raise UnauthorizedError("Refresh token revocado.")
    return session_response(user)


@auth_api_bp.post("/logout")
@token_required
def logout():
    revoke_token(g.token['jti'], token_expiration(g.token))

    # Si viene el refresh token y es válido y del mismo usuario, también se revoca
    refresh_token = (request.get_json(silent=True) or {}).get("refresh_token")
    if isinstance(refresh_token, str) and refresh_token:
        try:
            payload = decode_refresh_token(refresh_token)
            if payload["sub"] == g.token["sub"]:
                revoke_token(payload["jti"], token_expiration(payload))
        except jwt.InvalidTokenError:
            pass  # un refresh inválido o vencido no impide cerrar la sesión
    return '', HTTPStatus.NO_CONTENT

@auth_api_bp.get("/me")
@token_required
def me():
    return jsonify(user=user_to_dict(g.user)), HTTPStatus.OK