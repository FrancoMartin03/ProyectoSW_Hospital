from datetime import datetime, timezone
from http import HTTPStatus
from src.web.api import check_user_credentials          #metodo que esta en el init
from core.services.authService import AuthService

# g es la variable que provee flask para guardar datos durante la vida de un request. Se puede usar para pasar el usuario y el payload del token a las vistas.
from flask import Blueprint, jsonify, g, request

from .decorators import token_required, error_response
from .tokens import create_access_token

auth_api_bp = Blueprint("auth_api", __name__, url_prefix="/api/auth")

def user_to_dict(user):
    """Convierte un objeto de usuario en un diccionario para la respuesta JSON."""
    return {
        "id": user.user_id,
        "nombreCompleto": user.nombreCompleto,
        "role": user.rol.nombre if user.rol else "Sin Rol",
        "email": user.email,
        "sector": user.sector.nombre if user.sector else "Sin asignar",
        "permisos": [p.nombrePermiso for p in user.rol.permisos] if user.rol and user.rol.permisos else []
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

    try: 
        #user = check_user_credentials(email.strip(), password)
        user = AuthService.authenticate(email.strip(), password)      #Estaria mal usar la logica de validar el email, la contraseña y el estado del usuario que esta en authService.py
        token, expires_at = create_access_token(user)
        return jsonify(
                access_token=token,
                token_type="Bearer",
                expires_at=expires_at.isoformat(),
                user=user_to_dict(user)
            )
    except ValueError as e:                          #entonces si el servicio lanza un error con el mail o contraseña, se muestra aca.
        return error_response(str(e), HTTPStatus.UNAUTHORIZED)


@auth_api_bp.post("/logout")
@token_required
def logout():
    expires_at = datetime.fromtimestamp(g.token["exp"], timezone.utc) #momento en que expira el token
    AuthService.revoke_token(g.token['jti'], expires_at)
    return '', HTTPStatus.NO_CONTENT #204 

@auth_api_bp.get("/me")
@token_required
def me():
    return jsonify(user=user_to_dict(g.user))