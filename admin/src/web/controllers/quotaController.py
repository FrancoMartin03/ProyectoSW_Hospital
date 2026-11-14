from flask import Blueprint, jsonify, request, render_template, redirect, url_for, session, flash, g
from src.core.services.quotaService import QuotaService
from src.core.services.sectorService import SectorService
from src.core.enums.tipoComida_enum import TipoComida
from src.core.excepciones.excepciones import ForbiddenError, UnauthorizedError
from src.core.auth import get_user_by_id
from src.web.handlers.api_errors import registrar_errores_api

from src.web.handlers.pagination import parse_page_size
from src.web.handlers.permisos import permission_required
from math import ceil

quotas_view_bp = Blueprint('quotas_view', __name__, url_prefix='/cupos')

registrar_errores_api(quotas_view_bp)


def _sector_para_cupos():
    """Restringe al jefe a su sector; los demás usuarios autorizados consultan sin ese filtro."""
    usuario = g.user

    if usuario.rol.nombre == 'Jefe de Servicio':
        if usuario.sector_id is None:
            raise ForbiddenError(
                "El usuario no tiene un sector asignado."
            )

        return usuario.sector_id

    return None


@quotas_view_bp.route('/', methods=['GET'])
@permission_required('quota_index')
def index():
    "Muestra la pantalla de gestión de cupos, que consume la API de cupos."

    try:
        # get_sectors devuelve un diccionario paginado; los sectores vienen como SectorEntregaDTO
        sectores = [
            {'id': s.sector_id, 'nombre': s.nomb, 'activo': s.estado == 'Activo'}
            for s in SectorService.get_sectors()['sectores']
        ]
        tipos_comida = [t.value for t in TipoComida]

        success_payload = {
            "message": "Pantalla de cupos cargada con éxito.",
            "status": 200
        }
        print(f"[API CONSOLE LOG] 200 OK: {success_payload}")

    except Exception as e:
        error_payload = {"error": "Error al cargar la pantalla de cupos: " + str(e), "status": 500}
        print(f"[API CONSOLE LOG] 500 Internal Error: {error_payload}")

        flash("Error al cargar los sectores para la gestión de cupos.", "danger")
        return redirect(url_for('home'))

    return render_template('quotas/index.html', sectores=sectores, tipos_comida=tipos_comida)


def _listado_cupos():
    "Devuelve una lista de cupos con paginación y filtros opcionales."

    # Lee los filtros de la url.
    page = request.args.get('page', default=1, type=int)
    if page < 1:
        page = 1
    per_page = parse_page_size(request.args.get('per_page', 25))
    filters = {
        'sector_id': request.args.get('sector_id', type=int),
        'tipo_comida': request.args.get('tipo_comida', type=str)
    }
    sort = request.args.get('sort', 'asc')
    
    # Llama al servicio para obtener los cupos y el total.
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

    # Arma la respuesta
    return jsonify({
        'items': cuotas,
        'total': total,
        'page': page,
        'per_page': per_page,
        'pages': max(1, ceil(total / per_page))
    }), 200


# Operaciones del template privado, protegidas por sesión y CSRF.


def _cargar_usuario_de_sesion():
    """Carga el usuario vigente para aplicar su sector e identidad en el servicio."""
    user_id = session.get('user_id')
    if user_id is None:
        raise UnauthorizedError("Debe iniciar sesión para acceder a este recurso.")
    usuario = get_user_by_id(user_id)
    if usuario is None or not usuario.habilitado:
        raise UnauthorizedError("La sesión ya no es válida.")
    g.user = usuario


@quotas_view_bp.route('/api/', methods=['GET'])
@permission_required('quota_index')
def list_quotas_private():
    _cargar_usuario_de_sesion()
    return _listado_cupos()


@quotas_view_bp.route('/api/<int:quota_id>', methods=['GET'])
@permission_required('quota_show')
def get_quota_private(quota_id):
    _cargar_usuario_de_sesion()
    return jsonify(QuotaService.get_quota_by_id(quota_id, _sector_para_cupos())), 200


@quotas_view_bp.route('/api/', methods=['POST'])
@permission_required('quota_new')
def create_quota_private():
    _cargar_usuario_de_sesion()
    return jsonify(QuotaService.create_quota(request.get_json(silent=True))), 201


@quotas_view_bp.route('/api/<int:quota_id>', methods=['PUT'])
@permission_required('quota_update')
def update_quota_private(quota_id):
    _cargar_usuario_de_sesion()
    return jsonify(QuotaService.update_quota(quota_id, request.get_json(silent=True))), 200


@quotas_view_bp.route('/api/<int:quota_id>', methods=['DELETE'])
@permission_required('quota_destroy')
def delete_quota_private(quota_id):
    _cargar_usuario_de_sesion()
    QuotaService.delete_quota(quota_id)
    return '', 204
