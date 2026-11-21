from flask import Blueprint, request, jsonify, session, render_template, g
from src.core.excepciones.excepciones import ForbiddenError, ValidationError, UnauthorizedError
from src.core.auth import get_user_by_id
from src.core.services.requestService import RequestService
from src.core.enums.tipoComida_enum import TipoComida
from src.core.enums.tipoMenu_enum import TipoMenuEnum
from src.core.enums.pedido_enum import EstadoPedido
from src.core.enums.periodicidad_enum import Periodicidad
from src.web.handlers.pagination import parse_page_size
from src.core.services.sectorService import SectorService
from src.core.services.generalSettingsService import generalSettingsService
from src.web.handlers.permisos import permission_required
from src.web.handlers.api_errors import registrar_errores_api


requests_view_bp = Blueprint('requests_view', __name__, url_prefix='/pedidos')

registrar_errores_api(requests_view_bp)


def _es_admin():
    """Indica si el usuario logueado es el administrador del sistema."""
    return session.get('role') == 'Administrador'


def _sectores_activos():
    """Devuelve los sectores activos (id y nombre) para elegirlos en los formularios."""
    return [
        {'id': s.sector_id, 'nombre': s.nomb}
        for s in SectorService.get_sectors(filters={'estado': True})['sectores']
    ]


def _horario_corte():
    """Devuelve el horario de corte listo para utilizarlo en la interfaz."""
    return generalSettingsService.get_system_configuration().horario_corte.strftime('%H:%M')


@requests_view_bp.route('/', methods=['GET'])
@permission_required('request_index')
def index():
    "Muestra la pantalla de pedidos del sector, que consume la API de pedidos."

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
@permission_required('request_new')
def new():
    """Muestra la pantalla de alta de pedidos."""

    success_payload = {'message': 'Pantalla de nuevo pedido cargada con éxito.', 'status': 200}
    print(f"[API CONSOLE LOG] 200 OK: {success_payload}")

    return render_template(
        'requests/new.html',
        tipos_comida=[t.value for t in TipoComida],
        periodicidades=[p.value for p in Periodicidad],
        pedido_id=None,
        es_admin=_es_admin(),
        sectores=_sectores_activos(),
        horario_corte=_horario_corte(),
    )


@requests_view_bp.route('/<int:request_id>/editar', methods=['GET'])
@permission_required('request_update')
def edit(request_id):
    """Muestra la pantalla de edición de un pedido."""


    success_payload = {'message': 'Pantalla de edición de pedido cargada con éxito.', 'status': 200}
    print(f"[API CONSOLE LOG] 200 OK: {success_payload}")

    return render_template(
        'requests/new.html',
        tipos_comida=[t.value for t in TipoComida],
        periodicidades=[p.value for p in Periodicidad],
        pedido_id=request_id,
        es_admin=_es_admin(),
        sectores=_sectores_activos(),
        horario_corte=_horario_corte(),
    )


def _sector_para_pedidos():
    """Obtiene el alcance del usuario de la sesión; el administrador ve todos."""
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


def _listado_pedidos():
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
    return jsonify({'items': pedidos, 'total': total, 'page': page, 'per_page': per_page}), 200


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


@requests_view_bp.route('/api/', methods=['GET'])
@permission_required('request_index')
def list_requests_private():
    _cargar_usuario_de_sesion()
    return _listado_pedidos()


@requests_view_bp.route('/api/<int:request_id>', methods=['GET'])
@permission_required('request_show')
def get_request_private(request_id):
    _cargar_usuario_de_sesion()
    return jsonify(RequestService.get_request_by_id(request_id, _sector_para_pedidos())), 200


@requests_view_bp.route('/api/', methods=['POST'])
@permission_required('request_new')
def create_request_private():
    _cargar_usuario_de_sesion()
    data = request.get_json(silent=True)
    sector = _sector_para_creacion(data)
    return jsonify(RequestService.create_request(data, sector, g.user.user_id)), 201


@requests_view_bp.route('/api/personas/<string:dni>', methods=['GET'])
@permission_required('request_new')
def validate_person_private(dni):
    """Comprueba que una persona pueda incorporarse al pedido del sector."""
    _cargar_usuario_de_sesion()
    if _es_admin():
        sector_id = request.args.get('sector_id', type=int)
        sector = _sector_para_creacion({'sector_id': sector_id})
    else:
        sector = _sector_para_pedidos()

    persona = RequestService.validate_person_for_request(dni, sector)
    return jsonify({
        'dni': persona.dni,
        'nombre': persona.nombreCompleto,
        'tipo_persona': persona.tipo.TipoPersona,
        'tipo_menu': persona.tipoMenu.nombre if persona.tipoMenu else None,
    }), 200


@requests_view_bp.route('/api/<int:request_id>', methods=['PUT'])
@permission_required('request_update')
def update_request_private(request_id):
    _cargar_usuario_de_sesion()
    return jsonify(RequestService.update_request(
        request_id, request.get_json(silent=True), _sector_para_pedidos()
    )), 200


@requests_view_bp.route('/api/<int:request_id>', methods=['DELETE'])
@permission_required('request_destroy')
def delete_request_private(request_id):
    _cargar_usuario_de_sesion()
    RequestService.delete_request(request_id, _sector_para_pedidos())
    return '', 204
