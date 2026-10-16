from functools import wraps
from flask import flash, redirect, session, url_for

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
                flash("Debes iniciar sesión para acceder a esta sección.", "warning")
                return redirect(url_for("auth.login_form"))
            
            # se guarda la lista de permisos
            user_permissions = session.get('permissions', [])
            
            # se valida si el permiso que llego como parametro esta en el listado de la sesion
            if permission_name not in user_permissions:
                error_payload = {"error": "No posee los permisos necesarios para realizar esta acción.", "status": 403}
                print(f"[API CONSOLE LOG] 403 Forbidden: {error_payload}")
                
                flash("No tienes permisos suficientes para realizar esta acción.", "danger")
                return redirect(url_for("home"))

            return f(*args, **kwargs)
        return decorated_function
    return inner_decorator