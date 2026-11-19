import secrets

from flask import abort, request, session

API_BLUEPRINTS = {"auth_api", "authorizations_api", "general_settings_api", "health", "personnel_api", "sector_api", "summary_api", "quotas_api", "requests_api","deliveries_api","meals_api"}


def csrf_token():
    """Devuelve el token CSRF de la sesión, creándolo si todavía no existe."""
    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_urlsafe(32)
    return session["csrf_token"]


def verificar_csrf():
    """Rechaza con 400 los envíos de la app privada sin un token CSRF válido."""
    if request.method not in ("POST", "PUT", "PATCH", "DELETE") or request.blueprint in API_BLUEPRINTS:
        return
    enviado = request.form.get("csrf_token") or request.headers.get("X-CSRFToken")
    esperado = session.get("csrf_token")
    if not enviado or not esperado or not secrets.compare_digest(enviado.encode(), esperado.encode()):
        abort(400)


def init_csrf(app):
    """Registra la verificación CSRF y expone csrf_token() en las plantillas."""
    app.jinja_env.globals["csrf_token"] = csrf_token
    app.before_request(verificar_csrf)
