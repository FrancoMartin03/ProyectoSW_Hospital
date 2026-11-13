from datetime import datetime, timezone
from http import HTTPStatus
from src.core.services.authService import AuthService
from flask import Blueprint, jsonify, g, request, current_app
from google.oauth2 import id_token
from google.auth.transport import requests as google_requests

from src.core.auth import revoke_token
from .decorators import token_required
from .tokens import create_access_token
from src.core.excepciones.excepciones import ValidationError, UnauthorizedError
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
        "permisos": [p.nombrePermiso for p in user.rol.permisos] if user.rol and user.rol.permisos else []
    }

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
    token, expires_at = create_access_token(user)
    return jsonify(
        access_token=token,
        token_type="Bearer",
        expires_at=expires_at.isoformat(),
        user=user_to_dict(user)
    ), HTTPStatus.OK


@auth_api_bp.post("/google")
def google_login():
    """Endpoint operativo para la autenticación con Google desde Vue (Ampliación Etapa 2)."""
    data = request.get_json(silent=True) or {}
    token_id = data.get("token") or data.get("credential")

    if not token_id:
        raise ValidationError("El token de Google es requerido.")

    # Validación del ID Token de Google (firma, emisor, expiración y audiencia)
    client_id = current_app.config.get("GOOGLE_CLIENT_ID")
    idinfo = id_token.verify_oauth2_token(token_id, google_requests.Request(), client_id)

    email = idinfo.get("email")
    if not email:
        raise UnauthorizedError("No se pudo obtener el correo electrónico de Google.")

    # Se delega al servicio de autenticación la verificación del usuario en la base de datos
    user = AuthService.authenticate_with_google(email)
    
    # Se genera el token de acceso JWT para el usuario autenticado
    token, expires_at = create_access_token(user)
    return jsonify(
        access_token=token,
        token_type="Bearer",
        expires_at=expires_at.isoformat(),
        user=user_to_dict(user)
    ), HTTPStatus.OK


@auth_api_bp.post("/logout")
@token_required
def logout():
    expires_at = datetime.fromtimestamp(g.token["exp"], timezone.utc)
    revoke_token(g.token['jti'], expires_at)
    return '', HTTPStatus.NO_CONTENT 

@auth_api_bp.get("/me")
@token_required
def me():
    return jsonify(user=user_to_dict(g.user)), HTTPStatus.OK