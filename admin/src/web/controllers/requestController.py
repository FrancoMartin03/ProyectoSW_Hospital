from flask import Blueprint, request, jsonify, session, render_template, redirect, url_for, flash, g
from src.core.excepciones.excepciones import ForbiddenError, ValidationError
from src.core.services.requestService import RequestService
from src.core.enums.tipoComida_enum import TipoComida
from src.core.enums.tipoMenu_enum import TipoMenuEnum
from src.core.enums.pedido_enum import EstadoPedido
from src.core.enums.periodicidad_enum import Periodicidad
from src.web.handlers.pagination import parse_page_size
from src.core.services.sectorService import SectorService
from src.web.api.decorators import token_required, permission_required
from src.web.handlers.api_errors import registrar_errores_api


requests_bp = Blueprint('requests', __name__, url_prefix='/api/requests')
requests_view_bp = Blueprint('requests_view', __name__, url_prefix='/pedidos')

registrar_errores_api(requests_bp)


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


@requests_bp.route('/', methods=['POST'])
@token_required
@permission_required('request_new')
def create_request():
    """Crea pedidos usando la identidad del token y el manejo común de errores."""
    data = request.get_json(silent=True)
    sector = _sector_para_creacion(data)
    pedido = RequestService.create_request(data, sector, g.user.user_id)
    print(f"[API CONSOLE LOG] 201 Created: {{'message': 'Pedido creado con éxito.', 'status': 201}}")
    return jsonify(pedido), 201


@requests_bp.route('/<int:request_id>', methods=['GET'])
@token_required
@permission_required('request_show')
def get_request(request_id):
    """Devuelve un pedido dentro del sector autorizado."""
    pedido = RequestService.get_request_by_id(request_id, _sector_para_pedidos())
    print(f"[API CONSOLE LOG] 200 OK: {{'message': 'Pedido obtenido con éxito.', 'status': 200}}")
    return jsonify(pedido), 200


@requests_bp.route('/<int:request_id>', methods=['PUT'])
@token_required
@permission_required('request_update')
def update_request(request_id):
    """Modifica el detalle de un pedido; los errores se delegan al manejador."""
    sector = _sector_para_pedidos()
    pedido = RequestService.update_request(request_id, request.get_json(silent=True), sector)
    print(f"[API CONSOLE LOG] 200 OK: {{'message': 'Pedido actualizado con éxito.', 'status': 200}}")
    return jsonify(pedido), 200


@requests_bp.route('/', methods=['GET'])
@token_required
@permission_required('request_index')
def list_requests():
    """Lista pedidos con filtros y alcance determinado por el token."""
    sector = _sector_para_pedidos()
    page = max(1, request.args.get('page', default=1, type=int))
    per_page = parse_page_size(request.args.get('per_page', 25))
    filters = {campo: request.args.get(campo) for campo in
               ('fechainicio', 'fechafin', 'tipo_comida', 'tipo_menu', 'estado')}
    pedidos, total = RequestService.get_paginated_requests(
        sector, page=page, per_page=per_page, filters=filters
    )
    print(f"[API CONSOLE LOG] 200 OK: {{'message': 'Listado de pedidos obtenido con éxito.', 'status': 200}}")
    return jsonify({'items': pedidos, 'total': total, 'page': page, 'per_page': per_page}), 200


@requests_bp.route('/<int:request_id>', methods=['DELETE'])
@token_required
@permission_required('request_destroy')
def delete_request(request_id):
    """Elimina un pedido; el servicio valida recurso, sector y estado."""
    RequestService.delete_request(request_id, _sector_para_pedidos())
    print(f"[API CONSOLE LOG] 204 No Content: {{'message': 'Pedido eliminado con éxito.', 'status': 204}}")
    return '', 204
