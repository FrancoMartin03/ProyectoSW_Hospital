from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from src.core.services import userService


delivery_bp = Blueprint('deliveries', __name__, url_prefix='/api/deliveries')

@delivery_bp.route('/', methods=['GET'])
def list_deliveries():
    """Listar las entregas con filtros y paginación (máximo 25 por pág.)"""

@delivery_bp.route('/', methods=['POST'])
def register_delivery():
    """Registrar una entrega (con id de cada persona incluida, tipo_comida, etc.)"""
    """Retorna la entrega registrada con fecha, hora, usuario del sector comedor que la efectuó, etc."""
    """+ info en pág 32 y 33"""


@delivery_bp.route('/<int:delivery_id>', methods=['GET'])
def get_delivery(delivery_id):
    """Obtiene el detalle completo de una entrega"""

@delivery_bp.route('/summary',methods=['GET'])
def summary():
    """Obtiene el resumen de entregas, de una fecha o tipo_comida"""
    """totales autorizados vs entregados, filtrados por tipo_comida y tipo_menu"""