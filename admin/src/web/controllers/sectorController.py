from flask import Blueprint, render_template, request,jsonify, abort, session
from src.web.handlers.permisos import permission_required
from src.web.handlers.pagination import parse_page_size
from src.core.services.sectorService import SectorService
from src.core.services.userService import UserService
from datetime import date

sector_bp = Blueprint('sector', __name__, url_prefix='/api/sectors')

@sector_bp.route('/', methods=['GET'])
@permission_required('listar_sectores') 
def index():
    """obtener el listado de sectores"""
    estado =request.args.get('estado', 'activo').strip().lower()  # Por defecto muestra los activos
    if estado == 'todos': #Por defecto muestra los activos
        estado_bool = None
    #elif estado == 'inactivo':
     #   estado_bool=False
    else:
        estado_bool = True
    page = max(request.args.get('page',1, type=int), 1)
    per_page = parse_page_size(request.args.get('per_page', 25))
    filters = {
        "estado": estado_bool
    }
    result = SectorService.get_sectors(page=page, per_page=per_page,filters=filters)
    return render_template(
        'sectors/index.html',
        sectores=result["sectores"],
        pagination=result,
        estado_actual=estado,
        per_page=per_page,
        query_args={"estado": estado},
    )

@sector_bp.route('/<int:sector_id>', methods=['GET'])
@permission_required('listar_sectores')   
def get_sector(sector_id):
    """obtener un sector específico"""
    sector_dto= SectorService.get_sector_by_id(sector_id)
    if sector_dto is None:
        abort(404) 
    return render_template('sectors/sector_detallado.html', sector=sector_dto)

@sector_bp.route('/<int:sector_id>/personnel', methods=['GET'])
@permission_required('ver_personal_sector')
def get_sector_personnel():
    usuario_id = session.get('user_id')
    usuario=UserService.get_user_by_id(usuario_id)

    if usuario.role_name == "Jefe de Servicio":
        sector_id=usuario.sector_id
    else:
        sector_id= request.args.get('sector_id')
    
    if fecha == None:
        fecha==date.today()
    else:
        fecha=request.args.get('fecha')
    page = max(request.args.get('page',1, type=int), 1)
    per_page = parse_page_size(request.args.get('per_page', 25))
    filters={
        "sector":sector_id,
        "fecha": fecha
    }
    try:
        result = SectorService.get_sector_personnel(page=page, per_page=per_page, filters=filters)
    except:
        abort(400)
    return result