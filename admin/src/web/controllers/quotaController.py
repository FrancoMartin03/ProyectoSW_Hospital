from flask import Blueprint, jsonify, request, render_template, redirect, url_for, session, flash
from src.core.services.quotaService import QuotaService
from src.core.services.sectorService import SectorService
from src.core.enums.tipoComida_enum import TipoComida
from src.core.exceptions import ForbiddenSectorError, DuplicatedQuotaError
from src.web.handlers.sesion import sector_del_usuario
from src.web.handlers.permisos import permission_required
from src.web.handlers.pagination import parse_page_size
from src.core.validators.quotaValidator import validar_crear_cupo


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
        error_payload = {"error": "Usuario no autenticado.", "status": 401}
        print(f"[API CONSOLE LOG] 401 Unauthorized: {error_payload}")

        flash("Debés iniciar sesión para acceder a la gestión de cupos.", "warning")
        return redirect(url_for('auth.login_form'))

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


@quotas_bp.route('/<int:quota_id>', methods=['GET'])
@permission_required('ver_cupos')
def get_quota(quota_id):
    "Devuelve un cupo por su id."
    sector_usuario = _sector_para_cupos()
    try:
        cuota = QuotaService.get_quota_by_id(quota_id, sector_usuario=sector_usuario)
    except ForbiddenSectorError:
        error_payload = {'error': 'No tiene permiso para acceder a este cupo.', 'status': 403}
        print(f"[API CONSOLE LOG] 403 Forbidden: {error_payload}")
        return jsonify({'error': 'No tiene permiso para acceder a este cupo.'}), 403

    if cuota is None:
        error_payload = {'error': 'Cupo no encontrado', 'status': 404}
        print(f"[API CONSOLE LOG] 404 Not Found: {error_payload}")
        return jsonify({'error': 'Cupo no encontrado'}), 404

    success_payload = {'message': 'Cupo obtenido exitosamente.', 'status': 200, 'quota': cuota}
    print(f"[API CONSOLE LOG] 200 OK: {success_payload}")

    return jsonify(cuota), 200


@quotas_bp.route('/', methods=['POST'])
@permission_required('gestionar_cupos')
def create_quota():
    "Crea un nuevo cupo."
    data, errores = validar_crear_cupo(request.get_json(silent=True))

    if errores:
        error_payload = {'error': 'Datos inválidos.', 'status': 400, 'campos': errores}
        print(f"[API CONSOLE LOG] 400 Bad Request: {error_payload}")
        return jsonify(error_payload), 400
    try: 
        cuota = QuotaService.create_quota(data)
        success_payload = {'message': 'Cupo creado exitosamente.', 'status': 201, 'quota': cuota}
        print(f"[API CONSOLE LOG] 201 Created: {success_payload}")
        return jsonify(cuota), 201
    except ValueError as e:
        error_payload = {'error': str(e), 'status': 400}
        print(f"[API CONSOLE LOG] 400 Bad Request: {error_payload}")
        return jsonify({'error': str(e)}), 400
    except DuplicatedQuotaError as e:
        error_payload = {'error': str(e), 'status': 409}
        print(f"[API CONSOLE LOG] 409 Conflict: {error_payload}")
        return jsonify({'error': str(e)}), 409

@quotas_bp.route('/<int:quota_id>', methods=['PUT'])
@permission_required('gestionar_cupos')
def update_quota(quota_id):
    "Modifica un cupo existente."
    cuota = QuotaService.get_quota_by_id(quota_id)
    if cuota is None:
        error_payload = {'error': 'Cupo no encontrado', 'status': 404}
        print(f"[API CONSOLE LOG] 404 Not Found: {error_payload}")
        return jsonify({'error': 'Cupo no encontrado'}), 404

    data, errores = validar_crear_cupo(request.get_json(silent=True))
    
    if errores:
        error_payload = {'error': 'Datos inválidos.', 'status': 400, 'campos': errores}
        print(f"[API CONSOLE LOG] 400 Bad Request: {error_payload}")
        return jsonify(error_payload), 400

    if not isinstance(data,dict):
            error_payload = {'error': 'Datos inválidos.', 'status': 400}
            print(f"[API CONSOLE LOG] 400 Bad Request: {error_payload}")
            return jsonify({'error': 'Datos inválidos.'}), 400
    try: 
        cuota_actualizada = QuotaService.update_quota(quota_id, data)
        success_payload = {'message': 'Cupo actualizado exitosamente.', 'status': 200, 'quota': cuota_actualizada}
        print(f"[API CONSOLE LOG] 200 OK: {success_payload}")
        return jsonify(cuota_actualizada), 200
    except ValueError as e:
        error_payload = {'error': str(e), 'status': 400}
        print(f"[API CONSOLE LOG] 400 Bad Request: {error_payload}")
        return jsonify({'error': str(e)}), 400
    except DuplicatedQuotaError as e:
        error_payload = {'error': str(e), 'status': 409}
        print(f"[API CONSOLE LOG] 409 Conflict: {error_payload}")
        return jsonify({'error': str(e)}), 409


@quotas_bp.route('/', methods=['GET'])
@permission_required('ver_cupos')
def list_quotas():
    "Devuelve una lista de cupos con paginación y filtros opcionales."
    sector_usuario = _sector_para_cupos()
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
    try:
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

    except ValueError as e:
        error_payload = {'error': str(e), 'status': 400}
        print(f"[API CONSOLE LOG] 400 Bad Request: {error_payload}")
        return jsonify({'error': str(e)}), 400
    except ForbiddenSectorError:
        error_payload = {'error': 'No tiene permiso para acceder a este cupo.', 'status': 403}
        print(f"[API CONSOLE LOG] 403 Forbidden: {error_payload}")
        return jsonify({'error': 'No tiene permiso para acceder a este cupo.'}), 403

    # Arma la respuesta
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
        error_payload = {'error': 'Cupo no encontrado.', 'status': 404}
        print(f"[API CONSOLE LOG] 404 Not Found: {error_payload}")
        return jsonify({'error': 'Cupo no encontrado.'}), 404

    print("[API CONSOLE LOG] 204 No Content: {'message': 'Cupo eliminado exitosamente.', 'status': 204}")
    return '', 204