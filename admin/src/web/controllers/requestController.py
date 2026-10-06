from flask import Blueprint,request, jsonify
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




    