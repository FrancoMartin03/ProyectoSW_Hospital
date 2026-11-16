from http import HTTPStatus
from src.web.handlers.csv import responder_csv
from flask import Blueprint, jsonify, request, g

from src.core.services.summaryService import SummaryService
from src.core.services.sectorService import SectorService
from src.core.services.generalSettingsService import generalSettingsService
from src.core.excepciones.excepciones import ValidationError
from src.web.handlers.pagination import parse_page_size
from src.web.handlers.excel import responder_xlsx
from src.web.handlers.pdf import responder_pdf

from .decorators import token_required, error_response, permission_required

summary_api_bp = Blueprint("summary_api", __name__, url_prefix="/api/summaries")

def obtener_nombre_columna_grupo(agrupamiento):
    """Devuelve el nombre dinámico para la primera columna según el criterio de agrupamiento."""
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
    """Convierte un parámetro de consulta a entero mayor a cero si está presente."""
    valor = request.args.get(clave, "").strip()
    if not valor:
        return None
    if not valor.isdigit() or int(valor) <= 0:
        raise ValidationError(f"El filtro '{clave}' debe ser un número entero válido.")
    return int(valor)

def verificar_string(clave):
    """Obtiene y limpia un parámetro de consulta de tipo string."""
    valor = request.args.get(clave, "").strip()
    return valor if valor else None

def format_sectores(sectores):
    if isinstance(sectores, dict) and "sectores" in sectores:
        sectores_lista = sectores["sectores"]
    else:
        sectores_lista = sectores or []

    resultado = []
    for s in sectores_lista:
        sector_id = getattr(s, "sector_id", None) or (s.get("sector_id") if isinstance(s, dict) else None)
        nombre = getattr(s, "nomb", getattr(s, "nombre", None)) or (s.get("nombre") if isinstance(s, dict) else None)
        es_residentes = getattr(s, "es_residentes", None)
        if es_residentes is None and isinstance(s, dict):
            es_residentes = s.get("es_residentes", False)

        if sector_id and nombre:
            resultado.append({
                "id": sector_id,
                "nombre": nombre,
                "es_residentes": bool(es_residentes)
            })
    return resultado

def format_tipos_menu(tipos_menu):
    if isinstance(tipos_menu, dict) and "tipos_menu" in tipos_menu:
        lista = tipos_menu["tipos_menu"]
    elif isinstance(tipos_menu, dict) and "menu_types" in tipos_menu:
        lista = tipos_menu["menu_types"]
    elif isinstance(tipos_menu, list):
        lista = tipos_menu
    else:
        lista = []

    resultado = []
    for tm in lista:
        tm_id = getattr(tm, "tipo_menu_id", getattr(tm, "id", None)) or (tm.get("id") if isinstance(tm, dict) else None)
        nombre = getattr(tm, "nombre", None) or (tm.get("nombre") if isinstance(tm, dict) else None)
        if tm_id and nombre:
            resultado.append({"id": tm_id, "nombre": nombre})
    return resultado

def serializar_filas_resumen(result):
    return [dict(fila._mapping) for fila in result.get("resumen", [])]

def validar_formato_exportacion():
    """Valida que el parámetro 'formato' sea uno de los permitidos para exportar."""
    formato = request.args.get("formato", "").strip().lower() or None
    formatos_validos = ["csv", "xlsx", "pdf"]
    
    if formato and formato not in formatos_validos:
        raise ValidationError(f"El parámetro 'formato' es inválido. Valores permitidos: {', '.join(formatos_validos)}.")
        
    return formato

def extraer_parametros_comunes():
    """Extrae y valida los query params comunes de paginación y filtros para los resúmenes."""
    formato = validar_formato_exportacion()
    
    user_role = getattr(g.user, "rol", None)
    nombre_rol = getattr(user_role, "nombre", None) if user_role else None

    if formato and nombre_rol != "Servicio de Alimentación":
        raise PermissionError("Solo los usuarios con rol Servicio de Alimentación pueden exportar reportes.")

    agrupamiento = request.args.get("agrupamiento")
    page = max(request.args.get("page", 1, type=int), 1)
    per_page = parse_page_size(request.args.get("per_page", 25))
    
    sector = getattr(g.user, "sector_id", None) if nombre_rol == "Jefe de Servicio" else convertir_entero("sector")

    filters = {
        "fecha_desde": verificar_string("fecha_desde"),
        "fecha_hasta": verificar_string("fecha_hasta"),
        "sector": sector,
        "tipo_comida": verificar_string("tipo_comida"),
        "estado": verificar_string("estado"),
        "tipo_menu": convertir_entero("tipo_menu"),
        "condicion": verificar_string("condicion")
    }

    return formato, agrupamiento, page, per_page, filters


@summary_api_bp.get("/metadata")
@token_required
@permission_required("summary_index")
def get_metadata():
    try:
        sectores = SectorService.get_sectors()
        tipo_menu = generalSettingsService.get_paginated_menu_types()
        return jsonify({
            "sectores": format_sectores(sectores),
            "tipos_menu": format_tipos_menu(tipo_menu)
        }), HTTPStatus.OK
    except Exception as e:
        return error_response(str(e), HTTPStatus.INTERNAL_SERVER_ERROR)


@summary_api_bp.get("/requests")
@token_required
@permission_required("summary_requests_show")
def list_requests():
    try:
        formato, agrupamiento, page, per_page, filters = extraer_parametros_comunes()

        result = SummaryService.get_requests_summary(
            agrupamiento=agrupamiento, filters=filters, page=page, per_page=per_page, formato=formato
        )

        columna_grupo = obtener_nombre_columna_grupo(agrupamiento)
        encabezados = [columna_grupo, "Totales Regulares", "Totales Excepciones", "Totales Residentes", "Total Solicitudes"]

        if formato == "csv":
            return responder_csv(result, encabezados, "resumen_solicitudes.csv")
        elif formato == "xlsx":
            return responder_xlsx(result, encabezados, "resumen_solicitudes.xlsx")
        elif formato == "pdf":
            return responder_pdf(result, encabezados, "resumen_solicitudes.pdf")

        return jsonify({
            "agrupamiento": agrupamiento,
            "resumen": serializar_filas_resumen(result),
            "total": result.get("total", 0),
            "pages": result.get("pages", 1),
            "current_page": result.get("current_page", page),
            "per_page": per_page,
            "filters": filters
        }), HTTPStatus.OK
    except PermissionError as e:
        return error_response(str(e), HTTPStatus.FORBIDDEN)
    except ValidationError as e:
        return error_response(str(e), HTTPStatus.BAD_REQUEST)
    except Exception as e:
        return error_response(str(e), HTTPStatus.INTERNAL_SERVER_ERROR)


@summary_api_bp.get("/authorizations")
@token_required
@permission_required("summary_autorizations_show")
def list_authorizations():
    try:
        formato, agrupamiento, page, per_page, filters = extraer_parametros_comunes()

        result = SummaryService.get_authorizations_summary(
            agrupamiento=agrupamiento, filters=filters, page=page, per_page=per_page, formato=formato
        )

        columna_grupo = obtener_nombre_columna_grupo(agrupamiento)
        encabezados = [columna_grupo, "Total Pedidos", "Total Autorizados", "Diferencia", "Autorizados Regulares", "Autorizados Excepciones", "Autorizados Residentes"]

        if formato == "csv":
            return responder_csv(result, encabezados, "resumen_autorizaciones.csv")
        elif formato == "xlsx":
            return responder_xlsx(result, encabezados, "resumen_autorizaciones.xlsx")
        elif formato == "pdf":
            return responder_pdf(result, encabezados, "resumen_autorizaciones.pdf")

        return jsonify({
            "agrupamiento": agrupamiento,
            "resumen": serializar_filas_resumen(result),
            "total": result.get("total", 0),
            "pages": result.get("pages", 1),
            "current_page": result.get("current_page", page),
            "per_page": per_page,
            "filters": filters
        }), HTTPStatus.OK
    except PermissionError as e:
        return error_response(str(e), HTTPStatus.FORBIDDEN)
    except ValidationError as e:
        return error_response(str(e), HTTPStatus.BAD_REQUEST)
    except Exception as e:
        return error_response(str(e), HTTPStatus.INTERNAL_SERVER_ERROR)


@summary_api_bp.get("/deliveries")
@token_required
@permission_required("summary_deliveries_show")
def list_deliveries():
    try:
        formato, agrupamiento, page, per_page, filters = extraer_parametros_comunes()

        result = SummaryService.get_deliveries_summary(
            agrupamiento=agrupamiento, filters=filters, page=page, per_page=per_page, formato=formato
        )

        columna_grupo = obtener_nombre_columna_grupo(agrupamiento)
        encabezados = [columna_grupo, "Total Autorizados", "Total Entregas", "Diferencia", "Entregas Regulares", "Entregas Excepciones", "Entregas Residentes"]

        if formato == "csv":
            return responder_csv(result, encabezados, "resumen_entregas.csv")
        elif formato == "xlsx":
           return responder_xlsx(result, encabezados, "resumen_entregas.xlsx")
        elif formato == "pdf":
           return responder_pdf(result, encabezados, "resumen_entregas.pdf")

        return jsonify({
            "agrupamiento": agrupamiento,
            "resumen": serializar_filas_resumen(result),
            "total": result.get("total", 0),
            "pages": result.get("pages", 1),
            "current_page": result.get("current_page", page),
            "per_page": per_page,
            "filters": filters
        }), HTTPStatus.OK
    except PermissionError as e:
        return error_response(str(e), HTTPStatus.FORBIDDEN)
    except ValidationError as e:
        return error_response(str(e), HTTPStatus.BAD_REQUEST)
    except Exception as e:
        return error_response(str(e), HTTPStatus.INTERNAL_SERVER_ERROR)

@summary_api_bp.get("/comparison")
@token_required
@permission_required("summary_autorizations_show")
def list_general_comparison():
    try:
        formato, agrupamiento, page, per_page, filters = extraer_parametros_comunes()

        result = SummaryService.get_general_comparison_summary(
            agrupamiento=agrupamiento, filters=filters, page=page, per_page=per_page, formato=formato
        )

        columna_grupo = obtener_nombre_columna_grupo(agrupamiento)
        encabezados = [
            columna_grupo,
            "Pedidas Regulares",
            "Pedidas Excepciones",
            "Pedidas Residentes",
            "Total Pedidas",
            "Total Autorizadas",
            "Dif. Pedidas - Autorizadas",
            "Total Entregadas",
            "Dif. Autorizadas - Entregadas"
        ]

        if formato == "csv":
            return responder_csv(result, encabezados, "comparativa_general.csv")
        elif formato == "xlsx":
            return responder_xlsx(result, encabezados, "comparativa_general.xlsx")
        elif formato == "pdf":
            return responder_pdf(result, encabezados, "comparativa_general.pdf")

        return jsonify({
            "agrupamiento": agrupamiento,
            "resumen": serializar_filas_resumen(result),
            "totales": result.get("totales", {}),
            "total": result.get("total", 0),
            "pages": result.get("pages", 1),
            "current_page": result.get("current_page", page),
            "per_page": per_page,
            "filters": filters
        }), HTTPStatus.OK
    except PermissionError as e:
        return error_response(str(e), HTTPStatus.FORBIDDEN)
    except ValidationError as e:
        return error_response(str(e), HTTPStatus.BAD_REQUEST)
    except Exception as e:
        return error_response(str(e), HTTPStatus.INTERNAL_SERVER_ERROR)