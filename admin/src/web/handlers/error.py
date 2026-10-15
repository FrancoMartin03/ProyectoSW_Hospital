from dataclasses import dataclass
from flask import render_template

@dataclass
class Error:
    code: int
    message: str
    description: str

def error_404(error):
    error = Error(code=404,
    message='Página no encontrada',
    description='Lo sentimos, la página que estas buscando no existe.')
    return render_template('error.html', error=error), 404

def error_500(error):
    error = Error(code=500,
    message='Error interno del servidor',
    description='Lo sentimos, ocurrió un error inesperado en el servidor. Por favor, intenta nuevamente más tarde.')
    return render_template('error.html', error=error), 500

def error_401(error):
    error = Error(code=401,
    message='Sesión no iniciada',
    description='Debes iniciar sesión para acceder a esta página.')
    return render_template('error.html', error=error), 401

def error_403(error):
    error = Error(code=403,
    message='Acceso denegado',
    description='No tienes permisos suficientes para acceder a esta página.')
    return render_template('error.html', error=error), 401
