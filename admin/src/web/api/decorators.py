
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

        g.user = user
        g.token = payload
        return view(*args, **kwargs)

    return wrapped_view

# Para usar como en la app privada, solo con poner la linea de decorador @permission_required('nombre_permiso') debajo de @token_required, se verifica si el usuario tiene el permiso requerido. Si no lo tiene, devuelve 403.
def permission_required(permission_name):
    """
    Decorador para la API REST que verifica si el usuario autenticado (g.user) 
    posee el permiso requerido. Debe usarse siempre debajo de @token_required.
    """
    def decorator(view):
        @wraps(view)
        def wrapped_view(*args, **kwargs):
            # g.user ya fue inyectado previamente por @token_required
            if not getattr(g, 'user', None):
                return error_response("No autorizado.", HTTPStatus.UNAUTHORIZED)
            
            if not has_permission(g.user, permission_name):         #se llama a un metodo en /core/auth/__init__.py que verifica si el usuario tiene el permiso requerido
                return error_response(
                    "No cuenta con los permisos necesarios para realizar esta acción.", 
                    HTTPStatus.FORBIDDEN
                )
                
            return view(*args, **kwargs)
        return wrapped_view
    return decorator
