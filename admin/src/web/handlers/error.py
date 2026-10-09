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
    message='No autorizado',
    description='Lo sentimos, no tienes permisos para acceder a esta página.')
    return render_template('error.html', error=error), 401

#def register_error_handlers(app):
 # """Registra los manejadores de error en la aplicación."""
 # app.register_error_handler(404, error_404)