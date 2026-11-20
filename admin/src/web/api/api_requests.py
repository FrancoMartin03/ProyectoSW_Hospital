from math import ceil

from flask import Blueprint, g, jsonify, request

from src.core.excepciones.excepciones import ForbiddenError, ValidationError
from src.core.services.requestService import RequestService
from src.core.services.sectorService import SectorService
from src.web.handlers.api_errors import registrar_errores_api
from src.web.handlers.pagination import parse_page_size
from .decorators import permission_required, token_required


requests_api_bp = Blueprint('requests_api', __name__, url_prefix='/api/requests')
registrar_errores_api(requests_api_bp)


def _sector_para_pedidos():
    """Obtiene el alcance desde el token; el acceso administrativo previo se conserva."""
    if g.user.rol.nombre == 'Administrador':
        return None
    if g.user.sector_id is None:
        raise ForbiddenError("El usuario no tiene un sector asignado.")
    return g.user.sector_id


def _sector_para_creacion(data):
    """El jefe usa su sector; el administrador valida el sector elegido."""
    sector_id = _sector_para_pedidos()
    if g.user.rol.nombre != 'Administrador':
        return sector_id
    if not isinstance(data, dict) or type(data.get('sector_id')) is not int or data['sector_id'] <= 0:
        raise ValidationError("Elegí un sector válido.", campos={'sector_id': 'Debe ser un entero positivo.'})
    sector = SectorService.get_sector_by_id(data['sector_id'])
    if sector.estado != 'Activo':
        raise ValidationError("El sector está inactivo.", campos={'sector_id': 'El sector debe estar activo.'})
    return data['sector_id']


@requests_api_bp.route('/', methods=['POST'])
@token_required
@permission_required('request_new')
def create_request():
    """Crea pedidos usando la identidad del token y el manejo común de errores."""
    data = request.get_json(silent=True)
    sector = _sector_para_creacion(data)
    pedido = RequestService.create_request(data, sector, g.user.user_id)
    print(f"[API CONSOLE LOG] 201 Created: {{'message': 'Pedido creado con éxito.', 'status': 201}}")
    return jsonify(pedido), 201

@requests_api_bp.route('/preview', methods = ['POST'])
@token_required
@permission_required('request_new')
def preview_request():
    """Calcula las condiciones del pedido sin guardarlo."""
    data = request.get_json(silent=True)
    sector = _sector_para_creacion(data)
    preview = RequestService.preview_request(data, sector)
    print(f"[API CONSOLE LOG] 200 OK: {{'message': 'Previsualización calculada con éxito.', 'status': 200}}")
    return jsonify(preview), 200


@requests_api_bp.route('/<int:request_id>/preview', methods=['POST'])
@token_required
@permission_required('request_update')
def preview_request_update(request_id):
    """Calcula las condiciones de una edición sin guardar cambios."""
    preview = RequestService.preview_request_update(
        request_id,
        request.get_json(silent=True),
        _sector_para_pedidos(),
    )
    return jsonify(preview), 200

@requests_api_bp.route('/<int:request_id>', methods=['GET'])
@token_required
@permission_required('request_show')
def get_request(request_id):
    """Devuelve un pedido dentro del sector autorizado."""
    pedido = RequestService.get_request_by_id(request_id, _sector_para_pedidos())
    print(f"[API CONSOLE LOG] 200 OK: {{'message': 'Pedido obtenido con éxito.', 'status': 200}}")
    return jsonify(pedido), 200


@requests_api_bp.route('/<int:request_id>', methods=['PUT'])
@token_required
@permission_required('request_update')
def update_request(request_id):
    """Modifica el detalle de un pedido; los errores se delegan al manejador."""
    sector = _sector_para_pedidos()
    pedido = RequestService.update_request(request_id, request.get_json(silent=True), sector)
    print(f"[API CONSOLE LOG] 200 OK: {{'message': 'Pedido actualizado con éxito.', 'status': 200}}")
    return jsonify(pedido), 200


@requests_api_bp.route('/', methods=['GET'])
@token_required
@permission_required('request_index')
def list_requests():
    """Lista pedidos con filtros y alcance del usuario autenticado."""
    sector = _sector_para_pedidos()
    page = max(1, request.args.get('page', default=1, type=int))
    per_page = parse_page_size(request.args.get('per_page', 25))
    filters = {campo: request.args.get(campo) for campo in
               ('fechainicio', 'fechafin', 'tipo_comida', 'tipo_menu', 'estado')}
    pedidos, total = RequestService.get_paginated_requests(
        sector, page=page, per_page=per_page, filters=filters
    )
    print(f"[API CONSOLE LOG] 200 OK: {{'message': 'Listado de pedidos obtenido con éxito.', 'status': 200}}")
    return jsonify({
        'items': pedidos,
        'total': total,
        'page': page,
        'per_page': per_page,
        'pages': max(1, ceil(total / per_page)),
    }), 200


@requests_api_bp.route('/<int:request_id>', methods=['DELETE'])
@token_required
@permission_required('request_destroy')
def delete_request(request_id):
    """Elimina un pedido; el servicio valida recurso, sector y estado."""
    RequestService.delete_request(request_id, _sector_para_pedidos())
    print(f"[API CONSOLE LOG] 204 No Content: {{'message': 'Pedido eliminado con éxito.', 'status': 204}}")
    return '', 204
