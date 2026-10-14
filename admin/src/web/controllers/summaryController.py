from flask import Blueprint, render_template, request, jsonify, session
from src.core.services.userService import UserService
from src.core.services.summaryService import SummaryService
from src.core.services.sectorService import SectorService
from src.web.handlers.permisos import permission_required
from src.core.services.generalSettingsService import generalSettingsService

def convertir_entero(clave):
    valor=request.args.get(clave,'').strip()
    return int(valor) if valor.isdigit() else None

def verificar_string(clave):
    valor=request.args.get(clave,'').strip()
    return valor if valor else None


summary_bp = Blueprint('summary', __name__, url_prefix='/api/summaries')

@summary_bp.route('/', methods=['GET'])
@permission_required('ver_resumenes')
def index():
    #template para mostrar opciones de resumenes
    return render_template('summary/resumenes.html')
@summary_bp.route('/requests', methods=['GET'])
@permission_required('ver_resumen_pedidos') #decorador para verificar permisos
def list_requests():
    """obtener el resumen de pedidos de solicitudes de comida"""
    agrupamiento = request.args.get('agrupamiento') 
    sectores= SectorService.get_sectors() #para que se pueda hacer un select de sectores
    tipo_menu=generalSettingsService.get_paginated_menu_types() #para poder hacer select y enviar como filtro
    
    usuario_id = session.get('user_id')

    usuario=UserService.get_user_by_id(usuario_id)
    
    if usuario.role_name == "Jefe de Servicio": # verificación para restriccion de sector
        sector=usuario.sector_id
    else:
        sector=convertir_entero('sector')##sino hago una excepcion
    
    filters={
        "fecha_desde": verificar_string('fecha_desde'),
        "fecha_hasta": verificar_string('fecha_hasta'),
        "sector": sector,
        "tipo_comida": verificar_string('tipo_comida'),
        "estado": verificar_string('estado'),
        "tipo_menu": convertir_entero('tipo_menu'),
    }
    try:
        result = SummaryService.get_requests_summary(agrupamiento=agrupamiento, filters=filters)
    except ValueError as error:
        return jsonify({"error":str(error)}), 400
    return render_template('summary/resumen_pedidos.html',result=result,filters=filters, agrupamiento=agrupamiento, usuario=usuario, sectores=sectores, tipo_menu=tipo_menu)

@summary_bp.route('/authorizations', methods=['GET'])
@permission_required('ver_resumen_autorizaciones')
def list_authorizations():
    """obtener el resumen de autorizaciones"""
    agrupamiento = request.args.get('agrupamiento')
    sectores= SectorService.get_sectors()
    tipo_menu=generalSettingsService.get_paginated_menu_types()

    filters = {
        "fecha_desde": verificar_string('fecha_desde'),
        "fecha_hasta": verificar_string('fecha_hasta'),
        "sector": convertir_entero('sector'),
       "tipo_comida": verificar_string('tipo_comida'),
        "estado": verificar_string('estado'),
        "tipo_menu": convertir_entero('tipo_menu'),
    }

    try:
        result = SummaryService.get_authorizations_summary(agrupamiento=agrupamiento, filters=filters)
    except ValueError as error:
        return jsonify({"error":str(error)}), 400
    
    return render_template ('summary/resumen_autorizados.html',result=result,filters=filters, agrupamiento=agrupamiento, sectores=sectores, tipo_menu=tipo_menu)


@summary_bp.route('/deliveries', methods=['GET'])
@permission_required('ver_resumen_entregas')
def list_deliveries():
    """obtener el resumen de entregas"""
    agrupamiento = request.args.get('agrupamiento')
    sectores= SectorService.get_sectors()
    tipo_menu=generalSettingsService.get_paginated_menu_types()

    filters={
        "fecha_desde": verificar_string('fecha_desde'),
        "fecha_hasta": verificar_string('fecha_hasta'),
        "sector": convertir_entero('sector'),
        "tipo_comida": verificar_string('tipo_comida'),
        "estado": request.args.get('estado'),
        "tipo_menu": convertir_entero('tipo_menu'),
    }

    try:
        result = SummaryService.get_deliveries_summary(agrupamiento=agrupamiento, filters=filters)
    except ValueError as error:
        return jsonify({"error":str(error)}), 400

    return render_template ('summary/resumen_entregas.html',result=result,filters=filters, agrupamiento=agrupamiento, sectores=sectores, tipo_menu=tipo_menu)
    

