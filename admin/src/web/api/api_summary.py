from http import HTTPStatus
from web.handlers.csv import responder_csv
from flask import Blueprint, jsonify, request, g

from core.services.summaryService import SummaryService
from core.services.sectorService import SectorService
from core.services.generalSettingsService import generalSettingsService
from core.excepciones.excepciones import ValidationError
from web.handlers.pagination import parse_page_size
from .decorators import token_required, error_response, permission_required

summary_api_bp = Blueprint("summary_api", __name__, url_prefix="/api/summaries")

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
    """Auxiliar para formatear la lista de sectores para los select del frontend."""
    if isinstance(sectores, dict) and "sectores" in sectores:
        sectores_lista = sectores["sectores"]
    else:
        sectores_lista = sectores or []

    resultado = []
    for s in sectores_lista:
        sector_id = getattr(s, "sector_id", None) or (s.get("sector_id") if isinstance(s, dict) else None)
        nombre = getattr(s, "nomb", getattr(s, "nombre", None)) or (s.get("nombre") if isinstance(s, dict) else None)
        if sector_id and nombre:
            resultado.append({"id": sector_id, "nombre": nombre})
    return resultado


def format_tipos_menu(tipos_menu):
    """Auxiliar para formatear los tipos de menú para los select del frontend."""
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
    """Convierte las filas de SQLAlchemy a diccionarios serializables por Flask."""
    return [dict(fila._mapping) for fila in result.get("resumen", [])]


def validar_formato_y_permisos_exportacion():
    """
    Valida el parámetro 'formato' recibido en los query params.
    Si formato=='csv', verifica el permiso de rol requeridos.
    Retorna el valor del formato si es válido ('csv' o None).
    """
    formato = request.args.get("formato", "").strip().lower() or None
    
    if formato and formato != "csv":
        raise ValidationError("El parámetro 'formato' es inválido. Valores permitidos: 'csv'.")
        
    if formato == "csv":
        user_role = getattr(g.user, "rol", None)
        nombre_rol = getattr(user_role, "nombre", None) if user_role else None
        if nombre_rol != "Servicio de Alimentación":
            raise PermissionError("Acceso denegado. Se requiere el rol Servicio de Alimentación para exportar en CSV.")

    return formato

@summary_api_bp.get("/metadata")
@token_required
@permission_required("summary_index")
def get_metadata():
    """Devuelve las opciones para poblar los filtros dinámicos (sectores y tipos de menú)."""
    try:
        sectores = SectorService.get_sectors()
        tipo_menu = generalSettingsService.get_paginated_menu_types()

        return jsonify({
            "sectores": format_sectores(sectores),
            "tipos_menu": format_tipos_menu(tipo_menu)
        }), HTTPStatus.OK
    except Exception as e:
        return error_response(str(e), HTTPStatus.INTERNAL_SERVER_ERROR)

@summary_api_bp.get("/request")
@token_required
@permission_required("summary_requests_show")
def list_requests():
    """Obtiene el resumen de solicitudes de comida (paginado en JSON o exportación a CSV)."""
    try:
        formato = validar_formato_y_permisos_exportacion()

        agrupamiento = request.args.get("agrupamiento")
        user_role = getattr(g.user, "rol", None)
        nombre_rol = getattr(user_role, "nombre", None) if user_role else None

        # Restricción automática si el usuario autenticado es Jefe de Servicio
        if nombre_rol == "Jefe de Servicio":
            sector = getattr(g.user, "sector_id", None)
        else:
            sector = convertir_entero("sector")

        page = max(request.args.get("page", 1, type=int), 1)
        per_page = parse_page_size(request.args.get("per_page", 25))

        filters = {
            "fecha_desde": verificar_string("fecha_desde"),
            "fecha_hasta": verificar_string("fecha_hasta"),
            "sector": sector,
            "tipo_comida": verificar_string("tipo_comida"),
            "estado": verificar_string("estado"),
            "tipo_menu": convertir_entero("tipo_menu"),
            "condicion": verificar_string("condicion")
        }

        result = SummaryService.get_requests_summary(
            agrupamiento=agrupamiento,
            filters=filters,
            page=page,
            per_page=per_page,
            formato=formato
        )

        # Si se solicitó CSV, se genera la descarga del archivo
        if formato == "csv":
            encabezados = ["Grupo", "Totales Regulares", "Totales Excepciones", "Totales Residentes", "Total Solicitudes"]
            return responder_csv(result, encabezados, "resumen_solicitudes.csv")

        # Flujo estándar JSON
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


@summary_api_bp.get("/authorization")
@token_required
@permission_required("summary_autorizations_show")
def list_authorizations():
    """Obtiene el resumen de autorizaciones de comida (paginado en JSON o exportación a CSV)."""
    try:
        formato = validar_formato_y_permisos_exportacion()

        agrupamiento = request.args.get("agrupamiento")
        page = max(request.args.get("page", 1, type=int), 1)
        per_page = parse_page_size(request.args.get("per_page", 25))

        filters = {
            "fecha_desde": verificar_string("fecha_desde"),
            "fecha_hasta": verificar_string("fecha_hasta"),
            "sector": convertir_entero("sector"),
            "tipo_comida": verificar_string("tipo_comida"),
            "estado": verificar_string("estado"),
            "tipo_menu": convertir_entero("tipo_menu"),
            "condicion": verificar_string("condicion")
        }

        result = SummaryService.get_authorizations_summary(
            agrupamiento=agrupamiento,
            filters=filters,
            page=page,
            per_page=per_page,
            formato=formato
        )

        if formato == "csv":
            encabezados = ["Grupo", "Total Pedidos", "Total Autorizados", "Diferencia", "Autorizados Regulares", "Autorizados Excepciones", "Autorizados Residentes"]
            return responder_csv(result, encabezados, "resumen_autorizaciones.csv")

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


@summary_api_bp.get("/delivery")
@token_required
@permission_required("summary_deliveries_show")
def list_deliveries():
    """Obtiene el resumen de entregas de comida (paginado en JSON o exportación a CSV)."""
    try:
        formato = validar_formato_y_permisos_exportacion()

        agrupamiento = request.args.get("agrupamiento")
        page = max(request.args.get("page", 1, type=int), 1)
        per_page = parse_page_size(request.args.get("per_page", 25))

        filters = {
            "fecha_desde": verificar_string("fecha_desde"),
            "fecha_hasta": verificar_string("fecha_hasta"),
            "sector": convertir_entero("sector"),
            "tipo_comida": verificar_string("tipo_comida"),
            "estado": verificar_string("estado"),
            "tipo_menu": convertir_entero("tipo_menu"),
            "condicion": verificar_string("condicion")
        }

        result = SummaryService.get_deliveries_summary(
            agrupamiento=agrupamiento,
            filters=filters,
            page=page,
            per_page=per_page,
            formato=formato
        )

        if formato == "csv":
            encabezados = ["Grupo", "Total Autorizados", "Total Entregas", "Diferencia", "Entregas Regulares", "Entregas Excepciones", "Entregas Residentes"]
            return responder_csv(result, encabezados, "resumen_entregas.csv")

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