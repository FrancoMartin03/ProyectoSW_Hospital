from flask import Blueprint, jsonify, render_template, request, redirect, url_for, flash, session
from src.core.services.authorizationService import AuthorizationService
from src.core.services import userService


authorizations_bp = Blueprint('authorizations', __name__, url_prefix='/api/v1/authorizations')

# GET /api/v1/authorizations
@authorizations_bp.route('/', methods=['GET'])
def list_authorizations():
    """
    Listar pedidos, pendientes, autorizados o rechazados.
    Permite filtros y paginación
    """
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 25, type=int)

    filters = {
        "fecha_desde": request.args.get('fecha_desde'),
        "fecha_hasta": request.args.get('fecha_hasta'),
        "sector": request.args.get('sector'),
        "tipo_comida": request.args.get('tipo_comida'),
        "tipo_menu": request.args.get('tipo_menu'),
        "estado": request.args.get('estado')
    }

    resultado = AuthorizationService.get_paginated_requests(page=page, per_page=per_page, filters=filters)

    return render_template('authorization_list.html', authorizations=resultado['authorizations'], pagination=resultado['pagination'], filters=filters)

# GET /api/v1/authorizations/<request_id>
@authorizations_bp.route('/<int:request_id>', methods=['GET'])
def get_authorization_detail(request_id):
    """
    Obtener detalle de un pedido para autorización.
    """
    resultado = AuthorizationService.get_request_detail(request_id)

    if resultado is None:
        return jsonify({"error": "Pedido no encontrado o no está en estado CONFIRMADO"}), 404

    return render_template('authorization_detail.html', authorization=resultado)

# PUT /api/v1/authorizations/<request_id>
@authorizations_bp.route('/<int:request_id>', methods=['PUT'])
def authorize_request(request_id):
    """
    Autorizar o rechazar solicitudes de un pedido.
    Recibe un JSON con las decisiones de autorización para cada solicitud.
    """
    data = request.get_json() # Esperamos un JSON con la estructura: {"decisions": [{"solicitud_id": 1, "autorizada": True}, {"solicitud_id": 2, "autorizada": False}]}
    if data is None or "decisions" not in data: #"decisions" not in data significa que si no hay un campo "decisions" en el JSON recibido, entonces se considera inválido
        return jsonify({"error": "Datos inválidos. Se requiere un JSON con 'decisions'."}), 400

    user_id = session.get('user_id')  # Suponiendo que el ID del usuario está almacenado en la sesión

    try:
        resultado = AuthorizationService.authorize_request(request_id, user_id, data["decisions"])  
    except ValueError as ve:
        return jsonify({"Error al autorizar el pedido": str(ve)}), 400 #Puede ser que el pedido no exista o no esté en estado CONFIRMADO, o que las decisiones no coincidan con las solicitudes del pedido

    return render_template('authorization_result.html', authorization_result=resultado)
    # return jsonify({
    #     "message": "Pedido procesado correctamente",
    #     "authorization_result": resultado.get("resultado"),
    #     "authorization_time": resultado.get("fechahora"),
    #     "authorized_by": resultado.get("nombre_usuario"),
    # })


# POST /api/v1/authorizations/<request_id>/reject
@authorizations_bp.route('/<int:request_id>/reject', methods=['POST'])
def reject_request(request_id):
    """
    Rechazar completamente un pedido.
    """
    user_id = session.get('user_id')
    
    try:
        resultado = AuthorizationService.reject_request(request_id, user_id)
    except ValueError as ve:
        return jsonify({"error": str(ve)}), 400

    return render_template('authorization_result.html', authorization_result=resultado)



