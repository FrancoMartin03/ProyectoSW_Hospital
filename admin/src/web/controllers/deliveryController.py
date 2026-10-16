from flask import Blueprint, flash, render_template, request, session, redirect, url_for
from datetime import date
from src.core.enums.tipoComida_enum import TipoComida
from src.core.services.deliveryService import DeliveryService
from src.core.services.sectorService import SectorService
from src.web.handlers.permisos import permission_required
from src.web.handlers.pagination import parse_page_size

def obtener_query_args(agrupamiento, filters):
    """Construye y limpia los argumentos de consulta para la paginación y filtros."""
    query_args = {"agrupamiento": agrupamiento, **filters}
    return {
        key: value
        for key, value in query_args.items()
        if value is not None and value != ""
    }

delivery_bp = Blueprint('deliveries', __name__, url_prefix='/api/deliveries')

@delivery_bp.route('/', methods=['GET'])
@permission_required('ver_entregas')
def list_deliveries():
    """Lista las entregas registradas filtradas por fecha, sector, DNI, etc."""
    if session.get("user_id") is None:
        error_payload = {"error": "Usuario no autenticado.", "status": 401}
        print(f"[API CONSOLE LOG] 401 Unauthorized: {error_payload}")
        flash("Debés iniciar sesión para ver las entregas.", "warning")
        return redirect(url_for("auth.login_form"))

    agrupamiento = request.args.get('agrupamiento', '')
    page = max(request.args.get("page", 1, type=int), 1)
    per_page = parse_page_size(request.args.get("per_page", 25))
    filters = {
        "fecha_desde": request.args.get("fecha_desde", "").strip(),
        "fecha_hasta": request.args.get("fecha_hasta", "").strip(),
        "dni": request.args.get("dni", "").strip(),
        "sector": request.args.get("sector", "").strip(),
        "tipo_comida": request.args.get("tipo_comida", "").strip(),
    }

    try:
        resultado = DeliveryService.get_paginated_deliveries(
            page=page,
            per_page=per_page,
            filters=filters
        )
        
        success_payload = {
            "message": "Entregas obtenidas con éxito.",
            "status": 200,
            "total_registros": len(resultado.get("deliveries", []))
        }
        print(f"[API CONSOLE LOG] 200 OK: {success_payload}")

    except ValueError as e:
        error_payload = {"error": str(e), "status": 400}
        print(f"[API CONSOLE LOG] 400 Bad Request: {error_payload}")
        flash(str(e), "danger")
        return redirect(url_for("deliveries.list_deliveries"))

    return render_template(
        "deliveries/list_deliveries.html",
        entregas=resultado.get("deliveries", []),
        pagination=resultado,
        filters=filters,
        per_page=per_page,
        agrupamiento=agrupamiento,
        query_args=obtener_query_args(agrupamiento, filters)
    )

@delivery_bp.route('/register', methods=['GET', 'POST'])
@permission_required('registrar_entrega')
def register_deliveries_page():
    """Pantalla/Endpoint para registrar la entrega de viandas/comidas a personal."""
    if session.get("user_id") is None:
        error_payload = {"error": "Usuario no autenticado.", "status": 401}
        print(f"[API CONSOLE LOG] 401 Unauthorized: {error_payload}")
        flash("Debés iniciar sesión para registrar entregas.", "warning")
        return redirect(url_for("auth.login_form"))

    if request.method == 'POST':
        solicitud_id = request.form.get('solicitud_id')
        dni_retira = request.form.get('dni_retira')
        user_id = session.get('user_id')

        try:
            entrega = DeliveryService.register_deliveries(
                user_id=user_id,
                registro_dto=request.form
            )

            success_payload = {
                "message": "Entrega registrada con éxito.",
                "status": 200,
                "solicitud_id": solicitud_id
            }
            print(f"[API CONSOLE LOG] 200 OK: {success_payload}")
            flash("Entrega registrada con éxito.", "success")
            return redirect(url_for("deliveries.register_deliveries"))

        except ValueError as e:
            error_payload = {"error": str(e), "status": 400}
            print(f"[API CONSOLE LOG] 400 Bad Request: {error_payload}")
            flash(str(e), "danger")
            return redirect(url_for("deliveries.register_deliveries"))

    sectores = SectorService.get_sectors()
    per_page = parse_page_size(request.args.get("per_page", 25))
    pagination_mock = {"current_page": 1, "pages": 1, "total": 0}
    filters = {"fecha": date.today().isoformat(), "sector": ""}

    success_payload = {
        "message": "Pantalla de registro de entregas cargada con éxito.",
        "status": 200
    }
    print(f"[API CONSOLE LOG] 200 OK: {success_payload}")

    return render_template(
        "authorizedMeals/authorized_meals.html",
        sectores=sectores,
        filters=filters,
        pagination=pagination_mock,
        per_page=per_page,
        query_args=obtener_query_args("", filters)
    )

@delivery_bp.route('/summary', methods=['GET'])
@permission_required('ver_entregas')
def summary():
    """Muestra el resumen de entregas utilizando la plantilla summary.html."""
    if session.get("user_id") is None:
        error_payload = {"error": "Usuario no autenticado.", "status": 401}
        print(f"[API CONSOLE LOG] 401 Unauthorized: {error_payload}")
        flash("Debés iniciar sesión para ver el resumen.", "warning")
        return redirect(url_for("auth.login_form"))

    fecha = request.args.get("fecha", date.today().isoformat()).strip()
    tipo_comida = request.args.get("tipo_comida", "").strip()
    sector = request.args.get("sector", "").strip()

    filters = {
        "fecha": fecha,
        "tipo_comida": tipo_comida,
        "sector": sector,
    }

    try:
        resumen = DeliveryService.get_delivery_summary(filters=filters)
        sectores = SectorService.get_sectors()
        tipos_comida = [tipo.value for tipo in TipoComida]

        success_payload = {
            "message": "Resumen de entregas obtenido con éxito.",
            "status": 200,
            "total_registros": len(resumen)
        }
        print(f"[API CONSOLE LOG] 200 OK: {success_payload}")

    except ValueError as e:
        error_payload = {"error": str(e), "status": 400}
        print(f"[API CONSOLE LOG] 400 Bad Request: {error_payload}")
        flash(str(e), "danger")
        return redirect(url_for("deliveries.list_deliveries"))

    return render_template(
        "deliveries/summary.html",
        resumen=resumen,
        filters=filters,
        sectores=sectores,
        tipos_comida=tipos_comida
    )