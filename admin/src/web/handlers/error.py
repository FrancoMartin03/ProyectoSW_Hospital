from dataclasses import dataclass
from flask import jsonify, render_template, request

@dataclass
class Error:
    code: int
    message: str
    description: str

def error_400(error):
    if request.path.startswith("/api/"):
        return jsonify({"status": 400, "error": "La solicitud no es válida."}), 400
    error = Error(code=400,
                  message='Solicitud invalida',
                  description='La solicitud que realizaste no es válida. Por favor, verifica los datos e intenta nuevamente.')
    return render_template('error.html', error=error), 400

def error_404(error):
    if request.path.startswith("/api/"):
        return jsonify({"status": 404, "error": "El recurso solicitado no existe."}), 404
    error = Error(code=404,
    message='Página no encontrada',
    description='Lo sentimos, la página que estas buscando no existe.')
    return render_template('error.html', error=error), 404

def error_500(error):
    if request.path.startswith("/api/"):
        return jsonify({"status": 500, "error": "Ocurrió un error interno. Intentá nuevamente más tarde."}), 500
    error = Error(code=500,
    message='Error interno del servidor',
    description='Lo sentimos, ocurrió un error inesperado en el servidor. Por favor, intenta nuevamente más tarde.')
    return render_template('error.html', error=error), 500

def error_401(error):
    if request.path.startswith("/api/"):
        return jsonify({"status": 401, "error": "Debe iniciar sesión para acceder a este recurso."}), 401
    error = Error(code=401,
    message='Sesión no iniciada',
    description='Debes iniciar sesión para acceder a esta página.')
    return render_template('error.html', error=error), 401

def error_403(error):
    if request.path.startswith("/api/"):
        return jsonify({"status": 403, "error": "No tiene permisos para realizar esta operación."}), 403
    error = Error(code=403,
    message='Acceso denegado',
    description='No tienes permisos suficientes para acceder a esta página.')
    return render_template('error.html', error=error), 403
