from flask import Blueprint, flash, render_template, request, session, redirect, url_for, jsonify
from datetime import date
from src.core.enums.tipoComida_enum import TipoComida
from src.core.services.deliveryService import DeliveryService
from src.web.handlers.permisos import permission_required
from src.web.handlers.pagination import parse_page_size

delivery_bp = Blueprint('deliveries', __name__, url_prefix='/api/deliveries')

@delivery_bp.route('/', methods=['GET'])
@permission_required('ver_entregas')
def list_deliveries():
    """Lista las entregas registradas filtradas por fecha, sector, DNI, etc."""
    if session.get("user_id") is None:
        error_payload = {"error": "Usuario no autenticado.", "status": 401}
        print(f"[API CONSOLE LOG] 401 Unauthorized: {error_payload}")
        return redirect(url_for("auth.login_form"))

    page = max(request.args.get("page", 1, type=int), 1)
    per_page = parse_page_size(request.args.get("per_page", 25))
    filters = {
        "fecha": request.args.get("fecha", "").strip(),
        "dni": request.args.get("dni", "").strip(),
        "sector_id": request.args.get("sector_id", "").strip(),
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
        "deliveries/list.html",
        entregas=resultado.get("deliveries", []),
        pagination=resultado,
        filters=filters,
        per_page=per_page
    )

@delivery_bp.route('/register', methods=['GET', 'POST'])
@permission_required('registrar_entrega')
def register_deliveries_page():
    """Pantalla/Endpoint para registrar la entrega de viandas/comidas a personal."""
    if session.get("user_id") is None:
        error_payload = {"error": "Usuario no autenticado.", "status": 401}
        print(f"[API CONSOLE LOG] 401 Unauthorized: {error_payload}")
        return redirect(url_for("auth.login_form"))

    if request.method == 'POST':
        solicitud_id = request.form.get('solicitud_id')
        dni_retira = request.form.get('dni_retira')
        user_id = session.get('user_id')

        try:
            entrega = DeliveryService.register_delivery(
                solicitud_id=solicitud_id,
                dni_retira=dni_retira,
                registrado_por=user_id
            )

            success_payload = {
                "message": "Entrega registrada con éxito.",
                "status": 200,
                "solicitud_id": solicitud_id
            }
            print(f"[API CONSOLE LOG] 200 OK: {success_payload}")

            flash("Entrega registrada con éxito.", "success")
            return redirect(url_for("deliveries.register_deliveries_page"))

        except ValueError as e:
            error_payload = {"error": str(e), "status": 400}
            print(f"[API CONSOLE LOG] 400 Bad Request: {error_payload}")

            flash(str(e), "danger")
            return redirect(url_for("deliveries.register_deliveries_page"))

    return render_template("deliveries/register.html")

@delivery_bp.route('/summary', methods=['GET'])
@permission_required('ver_entregas')
def summary():
    """Muestra el resumen consolidado de entregas."""
    if session.get("user_id") is None:
        error_payload = {"error": "Usuario no autenticado.", "status": 401}
        print(f"[API CONSOLE LOG] 401 Unauthorized: {error_payload}")
        return redirect(url_for("auth.login_form"))

    fecha = request.args.get("fecha", date.today().isoformat()).strip()

    try:
        resumen = DeliveryService.get_summary_by_date(fecha)

        success_payload = {
            "message": f"Resumen de entregas obtenido para la fecha {fecha}.",
            "status": 200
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
        fecha=fecha
    )