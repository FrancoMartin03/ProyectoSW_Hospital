
from functools import wraps
from http import HTTPStatus

import jwt
from flask import jsonify, g, request

from src.core.auth import get_user_by_id, has_permission, is_token_revoked
from .tokens import decode_access_token


#Llevarlo a un archivo de utilidades (seguro se use en más de un lugar) y refactorizarlo para que cumpla con la definicion de decorador como tal. Asi no lo es.
def error_response(message, status):
    return jsonify(error=message), status

def token_required(view):
    """Deja pasar a la vista solo si el request trae un token valido
    si no, deevuelve 401. Deja al usuario en g.user y el payload en g.token"""

    @wraps(view)
    def wrapped_view(*args, **kwargs):
        # El header tiene que ser "Authorization: Bearer <token>"

        scheme, _, token = request.headers.get("Authorization", "").partition(" ")
        if scheme != "Bearer" or not token:
            return error_response("Token de acceso faltante o inválido.", HTTPStatus.UNAUTHORIZED)

        try:
            payload = decode_access_token(token)
        except jwt.ExpiredSignatureError:
            return error_response("Token de acceso expirado.", HTTPStatus.UNAUTHORIZED)

        except jwt.InvalidTokenError:
            return error_response("Token de acceso inválido.", HTTPStatus.UNAUTHORIZED)

        # Verificar si el token ha sido revocado
        if is_token_revoked(payload):
            return error_response("Token de acceso revocado.", HTTPStatus.UNAUTHORIZED)

        user_id = payload.get("sub")
        user = get_user_by_id(user_id)

        if not user:
            return error_response("Usuario no encontrado.", HTTPStatus.UNAUTHORIZED)

        g.user = user
        g.token = payload
        return view(*args, **kwargs)

    return wrapped_view

