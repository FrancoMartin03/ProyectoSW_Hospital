from flask import Blueprint, jsonify, request, render_template, redirect, url_for, session, flash
from src.core.services.quotaService import QuotaService
from src.core.services.sectorService import SectorService
from src.core.enums.tipoComida_enum import TipoComida
from src.core.exceptions import ForbiddenSectorError
from src.web.handlers.sesion import sector_del_usuario
from src.web.handlers.permisos import permission_required
from src.web.handlers.pagination import parse_page_size



quotas_bp = Blueprint('quotas', __name__, url_prefix='/api/quotas')
quotas_view_bp = Blueprint('quotas_view', __name__, url_prefix='/cupos')


def _sector_para_cupos():
    """Devuelve el sector al que se restringe la consulta, o None si no hay restricción."""
    if 'gestionar_cupos' in session.get('permissions', []):
        return None
    return sector_del_usuario()


@quotas_view_bp.route('/', methods=['GET'])
def index():
    "Muestra la pantalla de gestión de cupos, que consume la API de cupos."
    if 'user_id' not in session:
        flash('Tenés que iniciar sesión para ver los cupos.', 'warning')
        return redirect(url_for('auth.login_form'))

    # get_sectors devuelve un diccionario paginado; los sectores vienen como SectorEntregaDTO
    sectores = [
        {'id': s.sector_id, 'nombre': s.nomb, 'activo': s.estado == 'Activo'}
        for s in SectorService.get_sectors()['sectores']
    ]
    tipos_comida = [t.value for t in TipoComida]
    return render_template('quotas/index.html', sectores=sectores, tipos_comida=tipos_comida)



@quotas_bp.route('/<int:quota_id>', methods=['GET'])
@permission_required('ver_cupos')
def get_quota(quota_id):
    "Devuelve un cupo por su id."
    sector_usuario = _sector_para_cupos()
    try:
        cuota = QuotaService.get_quota_by_id(quota_id, sector_usuario=sector_usuario)
    except ForbiddenSectorError:
        return jsonify({'error': 'No tiene permiso para acceder a este cupo.'}), 403

    if cuota is None:
        return jsonify({'error': 'Cupo no encontrado'}), 404

    return jsonify(cuota), 200


@quotas_bp.route('/', methods=['POST'])
@permission_required('gestionar_cupos')
def create_quota():
    "Crea un nuevo cupo."
    data = request.get_json()
    try: 
        cuota = QuotaService.create_quota(data)
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    return jsonify(cuota), 201


@quotas_bp.route('/<int:quota_id>', methods=['PUT'])
@permission_required('gestionar_cupos')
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

    return jsonify(cuota), 200

@quotas_bp.route('/', methods=['GET'] )
@permission_required('ver_cupos')
def list_quotas():
    "Devuelve una lista de cupos con paginación y filtros opcionales."
    sector_usuario = _sector_para_cupos()
    # 1.Lee los filtros de la url.
    page = request.args.get('page', default=1, type=int)
    if page < 1:
        page = 1
    per_page = parse_page_size(request.args.get('per_page', 25))
    filters = {
        'sector_id': request.args.get('sector_id', type=int),
        'tipo_comida': request.args.get('tipo_comida', type=str)
    }
    sort = request.args.get('sort', 'asc')
    
    #2. Llama al servicio para obtener los cupos y el total.
    try:
        cuotas, total = QuotaService.get_paginated_quotas(
            page=page,
            per_page=per_page,
            filters=filters,
            sector_usuario=sector_usuario,
            sort=sort,
        )
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except ForbiddenSectorError:
        return jsonify({'error': 'No tiene permiso para acceder a este cupo.'}), 403

    #3. Arma la respuesta.
    return jsonify({
        'items': cuotas,
        'total': total,
        'page': page,
        'per_page': per_page,
    }), 200


@quotas_bp.route('/<int:quota_id>', methods=['DELETE'])
@permission_required('gestionar_cupos')
def delete_quota(quota_id):
    "Elimina un cupo existente."
    if not QuotaService.delete_quota(quota_id):
        return jsonify({'error': 'Cupo no encontrado.'}), 404
    return '', 204