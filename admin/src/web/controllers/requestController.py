from flask import Blueprint,request, jsonify, session, render_template, redirect, url_for
from src.core.exceptions import ForbiddenSectorError
from src.core.services.requestService import RequestService
from src.core.exceptions import AlreadyAuthorizedError, DuplicatedRequestError
from src.core.enums.tipoComida_enum import TipoComida
from src.core.enums.tipoMenu_enum import TipoMenuEnum
from src.core.enums.pedido_enum import EstadoPedido
from src.core.enums.periodicidad_enum import Periodicidad

requests_bp = Blueprint('requests', __name__, url_prefix='/api/requests')
requests_view_bp = Blueprint('requests_view', __name__, url_prefix='/pedidos')


@requests_view_bp.route('/', methods=['GET'])
def index():
    "Muestra la pantalla de pedidos del sector, que consume la API de pedidos."
    if 'user_id' not in session:
        return redirect(url_for('auth.login_form'))

    return render_template(
        'requests/index.html',
        tipos_comida=[t.value for t in TipoComida],
        tipos_menu=[t.value for t in TipoMenuEnum],
        estados=[e.value for e in EstadoPedido],
        periodicidades=[p.value for p in Periodicidad],
    )




@requests_bp.route('/', methods=['POST'])
def create_request():
    "Crea un nuevo pedido."
    data = request.get_json()
    if not data:
        return jsonify({'error': 'Faltan datos del pedido.'}), 400

    sector_usuario = session.get('sector_id')
    usuario_id = session.get('user_id')

    if sector_usuario is None or usuario_id is None:
        return jsonify({'error': 'No se ha iniciado sesión'}), 401
    
    try:
        pedido = RequestService.create_request(data, sector_usuario, usuario_id)
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except DuplicatedRequestError as e:
        return jsonify({'error': str(e)}), 409

    return jsonify(pedido), 201

@requests_bp.route('/<int:request_id>', methods=['GET'])
def get_request(request_id):
    "Devuelve un pedido por su id."
    sector_usuario = session.get('sector_id')
    if sector_usuario is None:
        return jsonify({'error': 'No se ha iniciado sesión'}), 401
    try:
        pedido = RequestService.get_request_by_id(request_id, sector_usuario)
    except ForbiddenSectorError as e:
        return jsonify({'error': str(e)}), 403
    if pedido is None:
        return jsonify({'error': 'Pedido no encontrado'}), 404

    return jsonify(pedido), 200

@requests_bp.route('/<int:request_id>', methods=['PUT'])
def update_request(request_id):
    "Modifica un pedido existente."
    sector_usuario = session.get('sector_id')
    if sector_usuario is None:
        return jsonify({'error': 'No se ha iniciado sesión'}), 401
    data = request.get_json()
    if not data:
        return jsonify({'error': 'Faltan datos del pedido.'}), 400
    try:
        pedido = RequestService.update_request(request_id, data, sector_usuario)
    except ForbiddenSectorError as e:
        return jsonify({'error': str(e)}), 403
    except AlreadyAuthorizedError as e:
        return jsonify({'error': str(e)}), 409
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    if pedido is None:
        return jsonify({'error': 'Pedido no encontrado'}), 404

    return jsonify(pedido), 200


@requests_bp.route('/', methods=['GET'])
def list_requests():
    "Devuelve una lista de pedidos con paginación y filtros opcionales."
    #1. Lee los filtros de la url.
    page = request.args.get('page', default=1, type=int)
    if page < 1:
        page = 1
    filters = {
        'fechainicio': request.args.get('fechainicio', type=str),
        'fechafin': request.args.get('fechafin', type=str),
        'tipo_comida': request.args.get('tipo_comida', type=str),
        'tipo_menu': request.args.get('tipo_menu', type=str),
        'estado': request.args.get('estado', type=str),
    }
    sector_usuario = session.get('sector_id')
    if sector_usuario is None:
        return jsonify({'error': 'No se ha iniciado sesión'}), 401

    #2. Llama al servicio para obtener los pedidos.
    try:
        pedidos, total = RequestService.get_paginated_requests(sector_usuario, page=page, filters=filters)
    except ValueError as e:
        return jsonify({'error': str(e)}), 400

    #3. Arma la respuesta.

    return jsonify({
        'items': pedidos,
        'total': total,
        'page': page,
    }), 200


@requests_bp.route('/<int:request_id>', methods=['DELETE'])
def delete_request(request_id):
    "Elimina un pedido existente."
    sector_usuario = session.get('sector_id')
    if sector_usuario is None:
        return jsonify({'error': 'No se ha iniciado sesión'}), 401
    try:
        pedido = RequestService.delete_request(request_id, sector_usuario)
    except ForbiddenSectorError as e:
        return jsonify({'error': str(e)}), 403
    except AlreadyAuthorizedError as e:
        return jsonify({'error': str(e)}), 409
    if pedido is None:
        return jsonify({'error': 'Pedido no encontrado'}), 404
    return '', 204

