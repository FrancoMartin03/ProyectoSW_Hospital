from flask import Blueprint, request, jsonify, session, render_template, redirect, url_for, flash, g
from core.exceptions import ForbiddenSectorError
from core.services.requestService import RequestService
from core.exceptions import AlreadyAuthorizedError, DuplicatedRequestError
from core.enums.tipoComida_enum import TipoComida
from core.enums.tipoMenu_enum import TipoMenuEnum
from core.enums.pedido_enum import EstadoPedido
from core.enums.periodicidad_enum import Periodicidad
from web.handlers.pagination import parse_page_size
from core.services.sectorService import SectorService
from web.api.decorators import token_required, permission_required


requests_bp = Blueprint('requests', __name__, url_prefix='/api/requests')
requests_view_bp = Blueprint('requests_view', __name__, url_prefix='/pedidos')


def _es_admin():
    """Indica si el usuario logueado es el administrador del sistema."""
    return session.get('role') == 'Administrador'


def _sectores_activos():
    """Devuelve los sectores activos (id y nombre) para elegirlos en los formularios."""
    return [
        {'id': s.sector_id, 'nombre': s.nomb}
        for s in SectorService.get_sectors(filters={'estado': True})['sectores']
    ]


@requests_view_bp.route('/', methods=['GET'])
def index():
    "Muestra la pantalla de pedidos del sector, que consume la API de pedidos."
    if 'user_id' not in session:
        error_payload = {'error': 'Usuario no autenticado.', 'status': 401}
        print(f"[API CONSOLE LOG] 401 Unauthorized: {error_payload}")

        flash("Debés iniciar sesión para ver los pedidos.", "warning")
        return redirect(url_for('auth.login_form'))

    success_payload = {'message': 'Pantalla de listado de pedidos cargada con éxito.', 'status': 200}
    print(f"[API CONSOLE LOG] 200 OK: {success_payload}")

    return render_template(
        'requests/index.html',
        tipos_comida=[t.value for t in TipoComida],
        tipos_menu=[t.value for t in TipoMenuEnum],
        estados=[e.value for e in EstadoPedido],
        periodicidades=[p.value for p in Periodicidad],
        es_admin=_es_admin(),
        sectores=_sectores_activos(),
    )


@requests_view_bp.route('/nuevo', methods=['GET'])
def new():
    """Muestra la pantalla de alta de pedidos."""
    if 'user_id' not in session:
        error_payload = {'error': 'Usuario no autenticado.', 'status': 401}
        print(f"[API CONSOLE LOG] 401 Unauthorized: {error_payload}")

        flash("Debés iniciar sesión para crear un nuevo pedido.", "warning")
        return redirect(url_for('auth.login_form'))

    success_payload = {'message': 'Pantalla de nuevo pedido cargada con éxito.', 'status': 200}
    print(f"[API CONSOLE LOG] 200 OK: {success_payload}")

    return render_template(
        'requests/new.html',
        tipos_comida=[t.value for t in TipoComida],
        periodicidades=[p.value for p in Periodicidad],
        pedido_id=None,
        es_admin=_es_admin(),
        sectores=_sectores_activos(),
    )


@requests_view_bp.route('/<int:request_id>/editar', methods=['GET'])
def edit(request_id):
    """Muestra la pantalla de edición de un pedido."""
    if 'user_id' not in session:
        error_payload = {'error': 'Usuario no autenticado.', 'status': 401}
        print(f"[API CONSOLE LOG] 401 Unauthorized: {error_payload}")

        flash('Tenés que iniciar sesión para editar un pedido.', 'warning')
        return redirect(url_for('auth.login_form'))


    success_payload = {'message': 'Pantalla de edición de pedido cargada con éxito.', 'status': 200}
    print(f"[API CONSOLE LOG] 200 OK: {success_payload}")

    return render_template(
        'requests/new.html',
        tipos_comida=[t.value for t in TipoComida],
        periodicidades=[p.value for p in Periodicidad],
        pedido_id=request_id,
        es_admin=_es_admin(),
        sectores=_sectores_activos(),
    )


@requests_bp.route('/', methods=['POST'])
@token_required
@permission_required('gestionar_pedidos')
def create_request():
    "Crea un nuevo pedido."
    data = request.get_json()
    if not data:
        error_payload = {'error': 'Faltan datos del pedido.', 'status': 400}
        print(f"[API CONSOLE LOG] 400 Bad Request: {error_payload}")
        return jsonify({'error': 'Faltan datos del pedido.'}), 400

    usuario_id = g.user.user_id
    if g.user.rol.nombre == 'Administrador':
        sector_usuario = data.get('sector_id')
        sector = SectorService.get_sector_by_id(sector_usuario) if isinstance(sector_usuario, int) else None
        if sector is None or sector.estado != 'Activo':
            error_payload = {'error': 'Elegí un sector válido.', 'status': 400}
            print(f"[API CONSOLE LOG] 400 Bad Request: {error_payload}")
            return jsonify({'error': 'Elegí un sector válido.'}), 400
    else:
        sector_usuario = g.user.sector_id
        if sector_usuario is None:
            error_payload = {'error': 'El usuario no tiene un sector asignado.', 'status': 403}
            print(f"[API CONSOLE LOG] 403 Forbidden: {error_payload}")
            return jsonify({'error': 'El usuario no tiene un sector asignado.'}), 403

    try:
        pedido = RequestService.create_request(data, sector_usuario, usuario_id)
        success_payload = {'message': 'Pedido creado con éxito.', 'status': 201, 'pedido': pedido}
        print(f"[API CONSOLE LOG] 201 Created: {success_payload}")
        return jsonify(pedido), 201
    except ValueError as e:
        error_payload = {'error': str(e), 'status': 400}
        print(f"[API CONSOLE LOG] 400 Bad Request: {error_payload}")
        return jsonify({'error': str(e)}), 400
    except DuplicatedRequestError as e:
        error_payload = {'error': str(e), 'status': 409}
        print(f"[API CONSOLE LOG] 409 Conflict: {error_payload}")
        return jsonify({'error': str(e)}), 409

@requests_bp.route('/<int:request_id>', methods=['GET'])
@token_required
@permission_required('gestionar_pedidos')
def get_request(request_id):
    "Devuelve un pedido por su id."
    es_admin = g.user.rol.nombre == 'Administrador'
    sector_usuario = None if es_admin else g.user.sector_id
    if sector_usuario is None and not es_admin:
        error_payload = {'error': 'El usuario no tiene un sector asignado.', 'status': 403}
        print(f"[API CONSOLE LOG] 403 Forbidden: {error_payload}")
        return jsonify({'error': 'El usuario no tiene un sector asignado.'}), 403
    try:
        pedido = RequestService.get_request_by_id(request_id, sector_usuario)
    except ForbiddenSectorError as e:
        error_payload = {'error': str(e), 'status': 403}
        print(f"[API CONSOLE LOG] 403 Forbidden: {error_payload}")
        return jsonify({'error': str(e)}), 403
    
    if pedido is None:
        error_payload = {'error': 'Pedido no encontrado', 'status': 404}
        print(f"[API CONSOLE LOG] 404 Not Found: {error_payload}")
        return jsonify({'error': 'Pedido no encontrado'}), 404

    success_payload = {'message': 'Pedido obtenido con éxito.', 'status': 200, 'pedido': pedido}
    print(f"[API CONSOLE LOG] 200 OK: {success_payload}")

    return jsonify(pedido), 200

@requests_bp.route('/<int:request_id>', methods=['PUT'])
@token_required
@permission_required('gestionar_pedidos')
def update_request(request_id):
    "Modifica un pedido existente."
    es_admin = g.user.rol.nombre == 'Administrador'
    sector_usuario = None if es_admin else g.user.sector_id
    if sector_usuario is None and not es_admin:
        error_payload = {'error': 'El usuario no tiene un sector asignado.', 'status': 403}
        print(f"[API CONSOLE LOG] 403 Forbidden: {error_payload}")
        return jsonify({'error': 'El usuario no tiene un sector asignado.'}), 403

    data = request.get_json()
    if not data:
        error_payload = {'error': 'Faltan datos del pedido.', 'status': 400}
        print(f"[API CONSOLE LOG] 400 Bad Request: {error_payload}")
        return jsonify({'error': 'Faltan datos del pedido.'}), 400

    try:
        pedido = RequestService.update_request(request_id, data, sector_usuario)
    except ForbiddenSectorError as e:
        error_payload = {'error': str(e), 'status': 403}
        print(f"[API CONSOLE LOG] 403 Forbidden: {error_payload}")
        return jsonify({'error': str(e)}), 403
    except AlreadyAuthorizedError as e:
        error_payload = {'error': str(e), 'status': 409}
        print(f"[API CONSOLE LOG] 409 Conflict: {error_payload}")
        return jsonify({'error': str(e)}), 409
    except ValueError as e:
        error_payload = {'error': str(e), 'status': 400}
        print(f"[API CONSOLE LOG] 400 Bad Request: {error_payload}")
        return jsonify({'error': str(e)}), 400

    if pedido is None:
        error_payload = {'error': 'Pedido no encontrado', 'status': 404}
        print(f"[API CONSOLE LOG] 404 Not Found: {error_payload}")
        return jsonify({'error': 'Pedido no encontrado'}), 404

    success_payload = {'message': 'Pedido actualizado con éxito.', 'status': 200, 'pedido': pedido}
    print(f"[API CONSOLE LOG] 200 OK: {success_payload}")

    return jsonify(pedido), 200


@requests_bp.route('/', methods=['GET'])
@token_required
@permission_required('gestionar_pedidos')
def list_requests():
    "Devuelve una lista de pedidos con paginación y filtros opcionales."
    # 1. Lee los filtros de la url.
    page = request.args.get('page', default=1, type=int)
    if page < 1:
        page = 1
    per_page = parse_page_size(request.args.get('per_page', 25))
    filters = {
        'fechainicio': request.args.get('fechainicio', type=str),
        'fechafin': request.args.get('fechafin', type=str),
        'tipo_comida': request.args.get('tipo_comida', type=str),
        'tipo_menu': request.args.get('tipo_menu', type=str),
        'estado': request.args.get('estado', type=str),
    }
    es_admin = g.user.rol.nombre == 'Administrador'
    sector_usuario = None if es_admin else g.user.sector_id
    if sector_usuario is None and not es_admin:
        error_payload = {'error': 'El usuario no tiene un sector asignado.', 'status': 403}
        print(f"[API CONSOLE LOG] 403 Forbidden: {error_payload}")
        return jsonify({'error': 'El usuario no tiene un sector asignado.'}), 403

    # 2. Llama al servicio para obtener los pedidos.
    try:
        pedidos, total = RequestService.get_paginated_requests(sector_usuario, page=page, per_page=per_page, filters=filters)
        
        success_payload = {
            'message': 'Listado de pedidos obtenido con éxito.',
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

    # 3. Arma la respuesta.
    return jsonify({
        'items': pedidos,
        'total': total,
        'page': page,
        'per_page': per_page,
    }), 200


@requests_bp.route('/<int:request_id>', methods=['DELETE'])
@token_required
@permission_required('gestionar_pedidos')
def delete_request(request_id):
    "Elimina un pedido existente."
    es_admin = g.user.rol.nombre == 'Administrador'
    sector_usuario = None if es_admin else g.user.sector_id
    if sector_usuario is None and not es_admin:
        error_payload = {'error': 'El usuario no tiene un sector asignado.', 'status': 403}
        print(f"[API CONSOLE LOG] 403 Forbidden: {error_payload}")
        return jsonify({'error': 'El usuario no tiene un sector asignado.'}), 403

    try:
        pedido = RequestService.delete_request(request_id, sector_usuario)
    except ForbiddenSectorError as e:
        error_payload = {'error': str(e), 'status': 403}
        print(f"[API CONSOLE LOG] 403 Forbidden: {error_payload}")
        return jsonify({'error': str(e)}), 403
    except AlreadyAuthorizedError as e:
        error_payload = {'error': str(e), 'status': 409}
        print(f"[API CONSOLE LOG] 409 Conflict: {error_payload}")
        return jsonify({'error': str(e)}), 409

    if pedido is None:
        error_payload = {'error': 'Pedido no encontrado', 'status': 404}
        print(f"[API CONSOLE LOG] 404 Not Found: {error_payload}")
        return jsonify({'error': 'Pedido no encontrado'}), 404

    success_payload = {'message': 'Pedido eliminado con éxito.', 'status': 204, 'request_id': request_id}
    print(f"[API CONSOLE LOG] 204 No Content: {success_payload}")

    return '', 204