from src.core.excepciones.excepciones import ValidationError
from flask import Blueprint, render_template, request, jsonify, session, flash, redirect, url_for
from src.core.services.userService import UserService
from src.core.services.summaryService import SummaryService
from src.core.services.sectorService import SectorService
from src.web.handlers.permisos import permission_required
from src.core.services.generalSettingsService import generalSettingsService
from src.web.handlers.pagination import parse_page_size

def convertir_entero(clave):
    """Funcion que usamos en controladores para convertir un string a entero
    si es vacio devuelve None, sino verifica que sea un numero mayor a 0, en caso de error levanta ValueError"""
    valor=request.args.get(clave,'').strip()
    if not valor:
        return None
    # si tiene valor pero no es entero y es menor 0 igual a cero
    if not valor.isdigit() or int(valor) <= 0:
        raise ValidationError(f"El filtro '{clave}' debe ser un número entero válido.")
    return int(valor)

def verificar_string(clave):
    """Verifica que un filtro sea de tipo string"""
    valor = request.args.get(clave, '').strip()
    return valor if valor else None

def obtener_query_args(agrupamiento, filters):
    query_args = {"agrupamiento": agrupamiento, **filters}
    return {
        key: value
        for key, value in query_args.items()
        if value is not None and value != "" 
    }


summary_bp = Blueprint('summary', __name__, url_prefix='/api/summaries')

@summary_bp.route('/', methods=['GET'])
@permission_required('summary_index')
def index():
    """Esta funcion lo que hace es mostrar el template con las distintas opciones de resumenes"""
    success_payload = {"message": "Pantalla de opciones de resúmenes cargada con éxito.", "status": 200}
    print(f"[API CONSOLE LOG] 200 OK: {success_payload}")
    return render_template('summary/resumenes.html')

@summary_bp.route('/requests', methods=['GET'])
@permission_required('summary_requests_show') # decorador para verificar permisos
def list_requests():
    """obtener el resumen de pedidos de solicitudes de comida, va a tener distintos filtros que se pasan al service
    dentro se obtienen sectores y tipos de menu, para hacer un select y poder filtrar, 
    se obtiene id de usuario de la session para ver si es Jefe de Servicio y solo dejar que vea su sector, hay paginacio
    en caso de error levanta excepcion y en exito devuelve pedidos"""
    try:
        agrupamiento = request.args.get('agrupamiento') 
        sectores = SectorService.get_sectors() # para que se pueda hacer un select de sectores
        tipo_menu = generalSettingsService.get_paginated_menu_types() # para poder hacer select y enviar como filtro
    
        usuario_id = session.get('user_id')
        usuario=UserService.get_user_by_id(usuario_id)
        if usuario.role_name == "Jefe de Servicio": # verificación para restriccion de sector
            sector=usuario.sector_id
        else:
            sector=convertir_entero('sector')##sino hago una excepcion


        page = max(request.args.get('page',1, type=int), 1)
        per_page = parse_page_size(request.args.get('per_page', 25))

    
        filters={
            "fecha_desde": verificar_string('fecha_desde'),
            "fecha_hasta": verificar_string('fecha_hasta'),
            "sector": sector,
            "tipo_comida": verificar_string('tipo_comida'),
            "estado": verificar_string('estado'),
            "tipo_menu": convertir_entero('tipo_menu'),
            "condicion": verificar_string('condicion')
    }
        result = SummaryService.get_requests_summary(agrupamiento=agrupamiento, filters=filters, page=page, per_page=per_page)
        success_payload = {"message": "Resumen de pedidos obtenido con éxito.", "status": 200, "agrupamiento": agrupamiento}
        print(f"[API CONSOLE LOG] 200 OK: {success_payload}")
    except ValidationError as err:
        print(f"[API CONSOLE LOG] 400 Bad Request: {err}")
        flash(str(err), "danger")
        return redirect(url_for('summary.list_requests'))
    except ValueError as err:
        print(f"[API CONSOLE LOG] 500 Internal Server Error: {err}")
        flash(str(err), "danger")
        return redirect(url_for('summary.list_requests'))
    return render_template(
        'summary/resumen_pedidos.html',
        result=result["resumen"],
        pagination=result,
        filters=filters,
        agrupamiento=agrupamiento,
        usuario=usuario,
        sectores=sectores,
        tipo_menu=tipo_menu,
        per_page=per_page,
        query_args=obtener_query_args(agrupamiento, filters),
    )

@summary_bp.route('/authorizations', methods=['GET'])
@permission_required('summary_autorizations_show')
def list_authorizations():
    """obtener el resumen de autorizaciones, tiene distintos filtros, se obtienen sectores y tipo menu, para poder filtrar por ellos
    se realiza paginacion, en try se obtienen los filtros elegidos y se envia a service, en caso de error se levanta excepcion
    sino se devuelve el listado con filtros"""
    try:
        agrupamiento = request.args.get('agrupamiento')
        sectores = SectorService.get_sectors()
        tipo_menu = generalSettingsService.get_paginated_menu_types()

        page = max(request.args.get('page', 1, type=int), 1)
        per_page = parse_page_size(request.args.get('per_page', 25))
        #empiezo el try ahi porque hay funciones que pueden dar un error
    
        filters = {
            "fecha_desde": verificar_string('fecha_desde'),
            "fecha_hasta": verificar_string('fecha_hasta'),
            "sector": convertir_entero('sector'),
            "tipo_comida": verificar_string('tipo_comida'),
            "estado": verificar_string('estado'),
            "tipo_menu": convertir_entero('tipo_menu'),
            "condicion": verificar_string('condicion')
        }
        result = SummaryService.get_authorizations_summary(agrupamiento=agrupamiento, filters=filters, page=page, per_page=per_page)
        
        success_payload = {"message": "Resumen de autorizaciones obtenido con éxito.", "status": 200, "agrupamiento": agrupamiento}
        print(f"[API CONSOLE LOG] 200 OK: {success_payload}")
    except ValidationError as err:
        print(f"[API CONSOLE LOG] 400 Bad Request: {err}")
        flash(str(err), "danger")
        return redirect(url_for('summary.list_authorizations'))
    except ValueError as err:
        print(f"[API CONSOLE LOG] 500 Internal Server Error: {err}")
        flash(str(err), "danger")
        return redirect(url_for('summary.list_authorizations'))
        
    return render_template(
        'summary/resumen_autorizados.html',
        result=result['resumen'],
        pagination=result,
        filters=filters,
        agrupamiento=agrupamiento,
        sectores=sectores,
        tipo_menu=tipo_menu,
        per_page=per_page,
        query_args=obtener_query_args(agrupamiento, filters),
    )


@summary_bp.route('/deliveries', methods=['GET']) 
@permission_required('summary_deliveries_show')
def list_deliveries():
    """obtener el resumen de entregas, van a haber distinrtos filtros, para poder filtrar por sectores y tipo menu
    se obtienen llamando al service correspondiente, se realiza paginacion, en try se envian filtros obtenidos a service,
    en caso de error se levanta una excepcion y sino se devuelve el listado de entregas con los filtros seleccionados"""
    try:
        agrupamiento = request.args.get('agrupamiento')
        sectores = SectorService.get_sectors()
        tipo_menu = generalSettingsService.get_paginated_menu_types()

        page = max(request.args.get('page', 1, type=int), 1)
        per_page = parse_page_size(request.args.get('per_page', 25))
        filters={
            "fecha_desde": verificar_string('fecha_desde'),
            "fecha_hasta": verificar_string('fecha_hasta'),
            "sector": convertir_entero('sector'),
            "tipo_comida": verificar_string('tipo_comida'),
            "estado": request.args.get('estado'),
            "tipo_menu": convertir_entero('tipo_menu'),
            "condicion": verificar_string('condicion')
        }

        result = SummaryService.get_deliveries_summary(agrupamiento=agrupamiento, filters=filters, page=page, per_page=per_page)
        
        success_payload = {"message": "Resumen de entregas obtenido con éxito.", "status": 200, "agrupamiento": agrupamiento}
        print(f"[API CONSOLE LOG] 200 OK: {success_payload}")
    except ValidationError as err:
        print(f"[API CONSOLE LOG] 400 Bad Request: {err}")
        flash(str(err), "danger")
        return redirect(url_for('summary.list_deliveries'))
    except ValueError as err:
        print(f"[API CONSOLE LOG] 500 Internal Server Error: {err}")
        flash(str(err), "danger")
        return redirect(url_for('summary.list_deliveries'))

    return render_template(
        'summary/resumen_entregas.html',
        result=result['resumen'],
        pagination=result,
        filters=filters,
        agrupamiento=agrupamiento,
        sectores=sectores,
        tipo_menu=tipo_menu,
        per_page=per_page,
        query_args=obtener_query_args(agrupamiento, filters),
    )