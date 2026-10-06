from flask import Blueprint,request, jsonify, session
from src.core.services.requestService import RequestService

requests_bp = Blueprint('requests', __name__, url_prefix='/api/requests')




@requests_bp.route('/', methods=['POST'])
def create_request():
    "Crea un nuevo pedido."
    data = request.get_json()
    try:
        pedido = RequestService.create_request(data)
    except ValueError as e:
        return jsonify({'error': str(e)}), 400

    return jsonify(pedido), 201

@requests_bp.route('/<int:request_id>', methods=['GET'])
def get_request(request_id):
    "Devuelve un pedido por su id."
    pedido = RequestService.get_request_by_id(request_id)
    if pedido is None:
        return jsonify({'error': 'Pedido no encontrado'}), 404

    return jsonify(pedido), 200

@requests_bp.route('/<int:request_id>', methods=['PUT'])
def update_request(request_id):
    "Modifica un pedido existente."
    pedido = RequestService.get_request_by_id(request_id)
    if pedido is None:
        return jsonify({'error': 'Pedido no encontrado'}), 404
    data = request.get_json()
    try: 
        pedido = RequestService.update_request(request_id, data)
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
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


    