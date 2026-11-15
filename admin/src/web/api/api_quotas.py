from math import ceil

from flask import Blueprint, g, jsonify, request

from src.core.excepciones.excepciones import ForbiddenError
from src.core.services.quotaService import QuotaService
from src.web.handlers.api_errors import registrar_errores_api
from src.web.handlers.pagination import parse_page_size
from .decorators import permission_required, token_required


quotas_api_bp = Blueprint('quotas_api', __name__, url_prefix='/api/quotas')
registrar_errores_api(quotas_api_bp)


def _sector_para_cupos():
    """Restringe al jefe a su sector; los demás usuarios autorizados consultan sin ese filtro."""
    usuario = g.user
    if usuario.rol.nombre == 'Jefe de Servicio':
        if usuario.sector_id is None:
            raise ForbiddenError("El usuario no tiene un sector asignado.")
        return usuario.sector_id
    return None


@quotas_api_bp.route('/<int:quota_id>', methods=['GET'])
@token_required
@permission_required('quota_show')
def get_quota(quota_id):
    """Devuelve un cupo respetando el sector del usuario autenticado."""
    sector_usuario = _sector_para_cupos()
    cuota = QuotaService.get_quota_by_id(quota_id, sector_usuario=sector_usuario)
    success_payload = {'message': 'Cupo obtenido exitosamente.', 'status': 200, 'quota': cuota}
    print(f"[API CONSOLE LOG] 200 OK: {success_payload}")
    return jsonify(cuota), 200


@quotas_api_bp.route('/', methods=['POST'])
@token_required
@permission_required('quota_new')
def create_quota():
    """Crea un nuevo cupo; los errores se resuelven con el manejador de la API."""
    cuota = QuotaService.create_quota(request.get_json(silent=True))
    success_payload = {'message': 'Cupo creado exitosamente.', 'status': 201, 'quota': cuota}
    print(f"[API CONSOLE LOG] 201 Created: {success_payload}")
    return jsonify(cuota), 201


@quotas_api_bp.route('/<int:quota_id>', methods=['PUT'])
@token_required
@permission_required('quota_update')
def update_quota(quota_id):
    """Modifica un cupo; los errores se resuelven con el manejador de la API."""
    cuota_actualizada = QuotaService.update_quota(quota_id, request.get_json(silent=True))
    success_payload = {'message': 'Cupo actualizado exitosamente.', 'status': 200, 'quota': cuota_actualizada}
    print(f"[API CONSOLE LOG] 200 OK: {success_payload}")
    return jsonify(cuota_actualizada), 200


@quotas_api_bp.route('/', methods=['GET'])
@token_required
@permission_required('quota_index')
def list_quotas():
    """Devuelve una lista de cupos con paginación y filtros opcionales."""
    page = request.args.get('page', default=1, type=int)
    if page < 1:
        page = 1
    per_page = parse_page_size(request.args.get('per_page', 25))
    filters = {
        'sector_id': request.args.get('sector_id', type=int),
        'tipo_comida': request.args.get('tipo_comida', type=str)
    }
    sort = request.args.get('sort', 'asc')
    sector_usuario = _sector_para_cupos()
    cuotas, total = QuotaService.get_paginated_quotas(
        page=page,
        per_page=per_page,
        filters=filters,
        sector_usuario=sector_usuario,
        sort=sort,
    )
    success_payload = {
        'message': 'Listado de cupos obtenido exitosamente.',
        'status': 200,
        'total': total,
        'page': page,
        'per_page': per_page
    }
    print(f"[API CONSOLE LOG] 200 OK: {success_payload}")
    return jsonify({
        'items': cuotas,
        'total': total,
        'page': page,
        'per_page': per_page,
        'pages': max(1, ceil(total / per_page))
    }), 200


@quotas_api_bp.route('/<int:quota_id>', methods=['DELETE'])
@token_required
@permission_required('quota_destroy')
def delete_quota(quota_id):
    """Elimina un cupo existente; el manejador común procesa los errores."""
    QuotaService.delete_quota(quota_id)
    print("[API CONSOLE LOG] 204 No Content: {'message': 'Cupo eliminado exitosamente.', 'status': 204}")
    return '', 204
