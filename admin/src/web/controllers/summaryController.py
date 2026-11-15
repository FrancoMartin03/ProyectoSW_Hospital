from src.web.handlers.csv import responder_csv
from src.core.excepciones.excepciones import ValidationError
from flask import Blueprint, render_template, request, jsonify, session, flash, redirect, url_for
from src.core.services.userService import UserService
from src.core.services.summaryService import SummaryService
from src.core.services.sectorService import SectorService
from src.web.handlers.permisos import permission_required
from src.core.services.generalSettingsService import generalSettingsService
from src.web.handlers.pagination import parse_page_size

def obtener_nombre_columna_grupo(agrupamiento):
    """Devuelve la etiqueta legible para la primera columna según el agrupamiento seleccionado."""
    nombres = {
        "sector": "Sector",
        "dia": "Día",
        "semana": "Semana de inicio",
        "mes": "Mes",
        "tipo_comida": "Tipo de comida",
        "tipo_menu": "Tipo de menú",
        "condicion": "Condición"
    }
    criterio = str(agrupamiento).strip().lower() if agrupamiento else "sector"
    return nombres.get(criterio, "Sector")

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
@permission_required('summary_requests_show')
def list_requests():
    """Obtener el resumen de pedidos de solicitudes de comida (vista HTML o descarga CSV)."""
    try:
        formato = request.args.get('formato', '').strip().lower() or None
        agrupamiento = request.args.get('agrupamiento') 
        sectores = SectorService.get_sectors()
        tipo_menu = generalSettingsService.get_paginated_menu_types()
    
        usuario_id = session.get('user_id')
        usuario = UserService.get_user_by_id(usuario_id)
        if usuario.role_name == "Jefe de Servicio":
            sector = usuario.sector_id
        else:
            sector = convertir_entero('sector')

        page = max(request.args.get('page', 1, type=int), 1)
        per_page = parse_page_size(request.args.get('per_page', 25))

        filters = {
            "fecha_desde": verificar_string('fecha_desde'),
            "fecha_hasta": verificar_string('fecha_hasta'),
            "sector": sector,
            "tipo_comida": verificar_string('tipo_comida'),
            "estado": verificar_string('estado'),
            "tipo_menu": convertir_entero('tipo_menu'),
            "condicion": verificar_string('condicion')
        }

        # Invocación al servicio pasando el parámetro 'formato'
        result = SummaryService.get_requests_summary(
            agrupamiento=agrupamiento, 
            filters=filters, 
            page=page, 
            per_page=per_page,
            formato=formato
        )

        # Si se pidió exportación a CSV
        if formato == 'csv':
            columna_grupo = obtener_nombre_columna_grupo(agrupamiento)
            encabezados = [columna_grupo, "Totales Regulares", "Totales Excepciones", "Totales Residentes", "Total Solicitudes"]
            return responder_csv(result, encabezados, "resumen_solicitudes.csv")

    except ValidationError as err:
        flash(str(err), "danger")
        return redirect(url_for('summary.list_requests'))
    except ValueError as err:
        flash(str(err), "danger")
        return redirect(url_for('summary.list_requests'))

    return render_template('summary/resumen_pedidos.html',result=result["resumen"],pagination=result,filters=filters,agrupamiento=agrupamiento,usuario=usuario,sectores=sectores,tipo_menu=tipo_menu,per_page=per_page,query_args=obtener_query_args(agrupamiento, filters),)


@summary_bp.route('/authorizations', methods=['GET'])
@permission_required('summary_autorizations_show')
def list_authorizations():
    """Obtener el resumen de autorizaciones (vista HTML o descarga CSV)."""
    try:
        formato = request.args.get('formato', '').strip().lower() or None
        agrupamiento = request.args.get('agrupamiento')
        sectores = SectorService.get_sectors()
        tipo_menu = generalSettingsService.get_paginated_menu_types()

        page = max(request.args.get('page', 1, type=int), 1)
        per_page = parse_page_size(request.args.get('per_page', 25))
    
        filters = {
            "fecha_desde": verificar_string('fecha_desde'),
            "fecha_hasta": verificar_string('fecha_hasta'),
            "sector": convertir_entero('sector'),
            "tipo_comida": verificar_string('tipo_comida'),
            "estado": verificar_string('estado'),
            "tipo_menu": convertir_entero('tipo_menu'),
            "condicion": verificar_string('condicion')
        }

        result = SummaryService.get_authorizations_summary(
            agrupamiento=agrupamiento, 
            filters=filters, 
            page=page, 
            per_page=per_page,
            formato=formato
        )

        if formato == 'csv':
            columna_grupo = obtener_nombre_columna_grupo(agrupamiento)
            encabezados = [columna_grupo, "Total Pedidos", "Total Autorizados", "Diferencia", "Autorizados Regulares", "Autorizados Excepciones", "Autorizados Residentes"]
            return responder_csv(result, encabezados, "resumen_autorizaciones.csv")

    except ValidationError as err:
        flash(str(err), "danger")
        return redirect(url_for('summary.list_authorizations'))
    except ValueError as err:
        flash(str(err), "danger")
        return redirect(url_for('summary.list_authorizations'))
        
    return render_template('summary/resumen_autorizados.html',result=result['resumen'],pagination=result,filters=filters,agrupamiento=agrupamiento,sectores=sectores,tipo_menu=tipo_menu,per_page=per_page,query_args=obtener_query_args(agrupamiento, filters),)


@summary_bp.route('/deliveries', methods=['GET']) 
@permission_required('summary_deliveries_show')
def list_deliveries():
    """Obtener el resumen de entregas (vista HTML o descarga CSV)."""
    try:
        formato = request.args.get('formato', '').strip().lower() or None
        agrupamiento = request.args.get('agrupamiento')
        sectores = SectorService.get_sectors()
        tipo_menu = generalSettingsService.get_paginated_menu_types()

        page = max(request.args.get('page', 1, type=int), 1)
        per_page = parse_page_size(request.args.get('per_page', 25))

        filters = {
            "fecha_desde": verificar_string('fecha_desde'),
            "fecha_hasta": verificar_string('fecha_hasta'),
            "sector": convertir_entero('sector'),
            "tipo_comida": verificar_string('tipo_comida'),
            "estado": verificar_string('estado'),
            "tipo_menu": convertir_entero('tipo_menu'),
            "condicion": verificar_string('condicion')
        }

        result = SummaryService.get_deliveries_summary(
            agrupamiento=agrupamiento, 
            filters=filters, 
            page=page, 
            per_page=per_page,
            formato=formato
        )

        if formato == 'csv':
            columna_grupo = obtener_nombre_columna_grupo(agrupamiento)
            encabezados = [columna_grupo, "Total Autorizados", "Total Entregas", "Diferencia", "Entregas Regulares", "Entregas Excepciones", "Entregas Residentes"]
            return responder_csv(result, encabezados, "resumen_entregas.csv")

    except ValidationError as err:
        flash(str(err), "danger")
        return redirect(url_for('summary.list_deliveries'))
    except ValueError as err:
        flash(str(err), "danger")
        return redirect(url_for('summary.list_deliveries'))

    return render_template('summary/resumen_entregas.html',result=result['resumen'],pagination=result,filters=filters,agrupamiento=agrupamiento,sectores=sectores,tipo_menu=tipo_menu,per_page=per_page,query_args=obtener_query_args(agrupamiento, filters),)