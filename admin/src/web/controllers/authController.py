from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from src.core.services import userService

# Blueprint para autenticacion
auth_bp = Blueprint('auth', __name__, url_prefix='/api/auth')

@auth_bp.route('/')
def index():
    """mostrar formulario de inicio de sesion / registro de usuario"""

@auth_bp.route('/login', methods=['POST'])
def login(user, password):
    """validacion de logueo y llamada a servicio para que consulte si esta registrado"""

@auth_bp.route('/logout', methods=['POST'])
def logout():
    """cierre de sesion"""

@auth_bp.route('/me', methods=['GET'])
def getMe():
    """ devuelve los datos del usuario autenticado (info especifica en pagina 22 de enunciado)"""



