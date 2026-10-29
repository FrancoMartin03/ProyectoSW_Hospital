from datatime import datetime, timezone
from http import HTTPStatus

from flask import Blueprint, jsonify, g, request

from .decorators import token_required, error_response
from .tokens import create_access_token

auth_api_bp = Blueprint("auth_api", __name__, url_prefix="/api/auth")

def user_to_dict(user):
    """Convierte un objeto de usuario en un diccionario para la respuesta JSON."""
    return {
        "id": user.id,
        "nombreCompleto": user.nombreCompleto,
        "role": user.role,
        "email": user.email,
        # Agregar otros campos según sea necesario
    }

@auth_api_bp.post("/login")
def login():
    data = request.get_json(silent=True) or {}
    email = data.get("email")
    password = data.get("password")

    if not isinstance(email, str) or not isinstance(password, str) \
            or not email.strip() or not password:
        return error_response("Email y contraseña son requeridos.", HTTPStatus.BAD_REQUEST)

    user = check_user_credentials(email.strip(), password)

    if user is None:
        return error_response("Credenciales inválidas.", HTTPStatus.UNAUTHORIZED)

    if not user.is_active:
        return error_response("Usuario inactivo.", HTTPStatus.UNAUTHORIZED)

    token, expires_at = create_access_token(user)
    return jsonify(
        access_token=token,
        token_type="Bearer",
        expires_at=expires_at.isoformat(),
        user=user_to_dict(user)
    )


@auth_api_bp.post("/logout")
@token_required
def logout():
    expires_at = datetime.fromtimestamp(g.token["exp"], timezone.utc) #momento en que expira el token
    revoke_token(g.token['jti'], expires_at)
    return '', HTTPStatus.NO_CONTENT #204 