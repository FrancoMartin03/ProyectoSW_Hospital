from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from src.core.services import userService


authorizations_bp = Blueprint('authorizations', __name__, url_prefix='/api/authorizations')

# GET /api/v1/authorizations
@authorizations_bp.route('/', methods=['GET'])
def list_authorizations():
    """
    Listar pedidos, pendientes, autorizados o rechazados.
    Permite filtros y paginación
    """

# GET /api/v1/authorizations/<request_id>
@authorizations_bp.route('/<int:request_id>', methods=['GET'])
def get_authorization_detail(request_id):
    """
    Obtener detalle de un pedido para autorización.
    """

# PUT /api/v1/authorizations/<request_id>
@authorizations_bp.route('/<int:request_id>', methods=['PUT'])
def authorize_request(request_id):
    """
    Autorizar o rechazar solicitudes de un pedido.
    Recibe un JSON con las decisiones de autorización para cada solicitud.
    """

# POST /api/v1/authorizations/<request_id>/reject
@authorizations_bp.route('/<int:request_id>/reject', methods=['POST'])
def reject_request(request_id):
    """
    Rechazar completamente un pedido.
    """

