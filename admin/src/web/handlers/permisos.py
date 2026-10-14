from functools import wraps
from flask import session, jsonify

#para pasarlo al template y ver que mostrar segun el permiso
def check_permission(permission_name: str) -> bool:
  """Verifica si el usuario autenticado tiene el permiso especificado."""
  if "user_id" not in session:
    return False

  user_permissions = session.get("permissions", [])
  return permission_name in user_permissions

def permission_required(permission_name):
    def inner_decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            # se verifica si hay una sesio activa
            if 'user_id' not in session:
                return jsonify({"error": "No autenticado"}), 401
            
            # se guarda la lista de permisos
            user_permissions = session.get('permissions', [])
            
            # se valida si el permiso que llego como parametro esta en el listado de la sesion
            if permission_name not in user_permissions:
                return jsonify({"error": "No posee permisos suficientes para realizar esta acción"}), 403

            return f(*args, **kwargs)
        return decorated_function
    return inner_decorator