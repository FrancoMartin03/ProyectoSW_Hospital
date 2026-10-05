from flask import Blueprint, jsonify, request
from src.core.services.quotaService import QuotaService

def cuota_a_dict(cuota):
    "Convierte un objeto Cuota a un diccionario."
    return {
        'id': cuota.cuota_id,
        'sector_id': cuota.sector_id,
        'tipoComida': cuota.tipoComida.value,
        'cupo_maximo': cuota.cupo_maximo,
        'fechaCreacion': cuota.fechaCreacion.isoformat(),
        'ultimaModificacion': cuota.ultimaModificacion.isoformat(),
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

@quotas_bp.route('/', methods=['GET'] )
def list_quotas():
    "Devuelve una lista de cupos con paginación y filtros opcionales."
    # 1.Lee los filtros de la url.
    page = request.args.get('page', default=1, type=int)
    if page < 1:
        page = 1
    filters = {
        'sector_id': request.args.get('sector_id', type=int),
        'tipo_comida': request.args.get('tipo_comida', type=str)
    }

    #2. Llama al servicio para obtener los cupos y el total.
    try:
        cuotas, total = QuotaService.get_paginated_quotas(page=page, filters=filters)
    except ValueError as e:
        return jsonify({'error': str(e)}), 400

    #3. Arma la respuesta.
    return jsonify({
        'items': [cuota_a_dict(c) for c in cuotas],
        'total': total,
        'page': page,
    }), 200