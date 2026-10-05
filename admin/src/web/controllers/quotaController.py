from flask import Blueprint, jsonify, request
from src.core.services.quotaService import QuotaService

def cuota_a_dict(cuota):
    "Convierte un objeto Cuota a un diccionario."
    return {
        'id': cuota.cuota_id,
        'sector_id': cuota.sector_id,
        'tipoComida': cuota.tipoComida.value,
        'cupo_maximo': cuota.cupo_maximo,
    }

quotas_bp = Blueprint('quotas', __name__, url_prefix='/api/quotas')



@quotas_bp.route('/<int:quota_id>', methods=['GET'])
def get_quota(quota_id):
    "Devuelve un cupo por su id."
    cuota = QuotaService.get_quota_by_id(quota_id)
    if cuota is None:
        return jsonify({'error': 'Cupo no encontrado'}), 404

    return jsonify(cuota_a_dict(cuota)), 200


@quotas_bp.route('/', methods=['POST'])
def create_quota():
    "Crea un nuevo cupo."
    data = request.get_json()
    try: 
        cuota = QuotaService.create_quota(data)
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    return jsonify(cuota_a_dict(cuota)), 201


@quotas_bp.route('/<int:quota_id>', methods=['PUT'])
def update_quota(quota_id):
    "Modifica un cupo existente."
    cuota = QuotaService.get_quota_by_id(quota_id)
    if cuota is None:
        return jsonify({'error': 'Cupo no encontrado'}), 404
    data = request.get_json()
    try: 
        cuota = QuotaService.update_quota(quota_id, data)
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    return jsonify(cuota_a_dict(cuota)), 200