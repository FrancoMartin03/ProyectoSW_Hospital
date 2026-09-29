from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from src.core.services import userService

# Blueprint para los usuarios, osea solo lo usaria el ADMIN
personnel_bp = Blueprint('personnel', __name__, url_prefix='/api/personnel')    #le puse personnel xq en el enunciado aparece asi

def is_admin():
    """Verifica si el usuario logueado en la sesión tiene rol Administrador."""
    

@personnel_bp.route('/')
def index():
    """Lista los usuarios con filtros y paginación (máx 25 por página)."""
    """Si es jefe de servicio devuelve una cosa y si es admin devuelve otra (mas info en pagina 24 del enunciado) """
    """En el enunciado tambien se da la opcion de crear un usuario (en esta ruta), osea llamar al endpoint /new-user"""
    #devuelve un listado de DTOs

@personnel_bp.route('/<int:user_id>', methods=['GET'])
def getPersonnel():
    """obtiene una persona (pagina 24 enunciado)"""
    #devuelve DTO

@personnel_bp.route('/new-user', methods=['GET', 'POST'])
def create():
    """Muestra el formulario de creación (GET) o procesa el alta (POST). (mas info en pagina 24 y 25 del enunciado)"""
    """solo puede crear el Jefe de servicio, ver reglas de negocio en enunciado"""
    #devuelve DTO de respuesta


@personnel_bp.route('/<int:user_id>/edit', methods=['PUT'])
def update(user_id):
    """Muestra el formulario de edición (GET) o procesa la actualización (POST)."""
    #devuelve DTO


@personnel_bp.route('/<int:user_id>/toggle-status', methods=['POST'])
def toggle_status(user_id):
    """Bloquea o desbloquea un usuario."""
    #devuelve DTO


@personnel_bp.route('/<int:user_id>/delete', methods=['DELETE'])
def delete(user_id):
    """Elimina lógicamente o fisicamente a un usuario según sus dependencias. (mas info en pagina 26 del enunciado)"""
    #devuelve DTO
    