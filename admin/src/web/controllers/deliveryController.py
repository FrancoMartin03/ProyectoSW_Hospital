from flask import Blueprint, render_template, request, redirect, url_for, flash, session, jsonify
from dataclasses import asdict
from datetime import date
from src.core.services.deliveryService import (
    DeliveryService,
    AmbiguousAuthorizedMealError,
    InvalidMealTypeError,
    InvalidPersonDNIError,
    InvalidResponsibleError,
    MealAlreadyDeliveredError,
    MealNotAuthorizedError,
)
from src.core.DTOs.delivery_dto import RegistrarEntregasDTO
from src.core.enums.solicitud_enum import EstadoSolicitud
from src.core.enums.tipoComida_enum import TipoComida
from src.web.handlers.permisos import permission_required
from src.web.handlers.pagination import parse_page_size

delivery_bp = Blueprint('deliveries', __name__, url_prefix='/api/deliveries')

@delivery_bp.route('/', methods=['GET'])
@permission_required('listar_entregas')
def list_deliveries():
    """Listar las entregas con filtros y paginación (máximo 25 por pág.)"""
    if session.get("user_id") is None:
        error_payload = {"error": "Usuario no autenticado.", "status": 401}
        print(f"[API CONSOLE LOG] 401 Unauthorized: {error_payload}")
        flash("Debés iniciar sesión para ver las entregas.", "warning")
        return redirect(url_for("auth.login_form"))

    page = max(request.args.get('page', 1, type=int), 1)
    per_page = parse_page_size(request.args.get("per_page", 25))
    filters = {
        "fecha_desde": request.args.get("fecha_desde", ""),
        "fecha_hasta": request.args.get("fecha_hasta", ""),
        "sector": request.args.get("sector_id", type=int),
        "tipo_comida": request.args.get("tipo_comida", ""),
    }

    try:
        resultado = DeliveryService.get_paginated_deliveries(
            page=page, per_page=per_page, filters=filters
        )
        sectores = DeliveryService.get_delivery_sectors()
        tipos_comida = [tipo.value for tipo in TipoComida]
    except ValueError as error:
        error_payload = {"error": str(error), "status": 400}
        print(f"[API CONSOLE LOG] 400 Bad Request (UI redirect: 302 Found): {error_payload}")
        flash(str(error), "danger")
        return redirect(url_for("deliveries.list_deliveries"))

    response = render_template(
        "deliveries/list_deliveries.html",
        entregas=resultado["deliveries"],
        pagination=resultado,
        filters=filters,
        sectores=sectores,
        tipos_comida=tipos_comida,
        per_page=per_page,
        query_args={
            "fecha_desde": filters["fecha_desde"],
            "fecha_hasta": filters["fecha_hasta"],
            "sector_id": filters["sector"],
            "tipo_comida": filters["tipo_comida"],
        },
    )
    success_payload = {
        "message": "Entregas obtenidas con éxito.",
        "status": 200,
        "total_registros": len(resultado.get("deliveries", [])),
    }
    print(f"[API CONSOLE LOG] 200 OK: {success_payload}")
    return response, 200
    # jsonify({
    #    "total": resultado["total"],
    #    "pages": resultado["pages"],
    #    "current_page": resultado["current_page"],
    #    "deliveries": [asdict(d) for d in resultado["deliveries"]]
    # }), 200


@delivery_bp.route('/register', methods=['GET'])
@permission_required('registrar_entregas')
def register_deliveries_page():
    """Muestra el formulario para registrar entregas."""
    if session.get("user_id") is None:
        error_payload = {"error": "Usuario no autenticado.", "status": 401}
        print(f"[API CONSOLE LOG] 401 Unauthorized: {error_payload}")
        flash("Debés iniciar sesión para registrar entregas.", "warning")
        return redirect(url_for("auth.login_form"))

    return render_template("deliveries/register_deliveries.html"), 200


@delivery_bp.route('/', methods=['POST'])
@permission_required('registrar_entregas')
def register_delivery():
    """Registra las comidas autorizadas indicadas en el cuerpo JSON."""

    user_id = session.get("user_id")
    if user_id is None:
        error_payload = {"error": "Usuario no autenticado.", "status": 401}
        print(f"[API CONSOLE LOG] 401 Unauthorized: {error_payload}")
        flash("Debés iniciar sesión para registrar entregas.", "warning")
        return redirect(url_for("auth.login_form"))

    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        message = "El cuerpo debe ser un objeto JSON válido"
        error_payload = {"error": message, "status": 400}
        print(f"[API CONSOLE LOG] 400 Bad Request: {error_payload}")
        flash(message, "danger")
        return jsonify(error_payload), 400

    personas = data.get("personas")
    if not isinstance(personas, list) or not personas:
        message = "Se debe indicar al menos 1 persona"
        error_payload = {"error": message, "status": 400}
        print(f"[API CONSOLE LOG] 400 Bad Request: {error_payload}")
        flash(message, "warning")
        return jsonify(error_payload), 400
    try:
        registro_dto = RegistrarEntregasDTO.from_payload(data)
        DeliveryService.register_deliveries(user_id, registro_dto)

        success_payload = {"mensaje": "Entregas registradas exitosamente", "status": 200}
        print(f"[API CONSOLE LOG] 200 OK: {success_payload}")
        flash(success_payload["mensaje"], "success")
        return jsonify(success_payload), 200

    except TypeError as e:
        message = "Formato de datos de persona inválido"
        error_payload = {"error": message, "detalles": str(e), "status": 400}
        print(f"[API CONSOLE LOG] 400 Bad Request: {error_payload}")
        flash(message, "danger")
        return jsonify(error_payload), 400

    except MealNotAuthorizedError as error:
        error_payload = {"error": f"El DNI {error.dni} no posee autorización vigente para esa comida.","status": 400,}
        print(f"[API CONSOLE LOG] 400 Bad Request: {error_payload}")
        flash(error_payload["error"], "warning")
        return jsonify(error_payload), 400

    except MealAlreadyDeliveredError as error:
        error_payload = {"error": f"La comida de {error.dni} ya fue entregada o está duplicada.","status": 409,}
        print(f"[API CONSOLE LOG] 409 Conflict: {error_payload}")
        flash(error_payload["error"], "warning")
        return jsonify(error_payload), 409

    except InvalidMealTypeError as error:
        error_payload = {"error": f"Tipo de comida inválido para {error.dni}.","status": 400,}
        print(f"[API CONSOLE LOG] 400 Bad Request: {error_payload}")
        flash(error_payload["error"], "warning")
        return jsonify(error_payload), 400

    except InvalidPersonDNIError as error:
        error_payload = {
            "error": f"El DNI de la persona {error.dni} no es válido.",
            "status": 400,
        }
        print(f"[API CONSOLE LOG] 400 Bad Request: {error_payload}")
        flash(error_payload["error"], "warning")
        return jsonify(error_payload), 400

    except (InvalidResponsibleError, AmbiguousAuthorizedMealError) as error:
        error_payload = {"error": str(error), "status": 400}
        print(f"[API CONSOLE LOG] 400 Bad Request: {error_payload}")
        flash(error_payload["error"], "warning")
        return jsonify(error_payload), 400


@delivery_bp.route('/meal-info', methods=['GET'])
@permission_required('registrar_entregas_agregar')
def delivery_meal_info():
    """Devuelve el menú de una solicitud autorizada para agregarla al retiro."""
    dni = request.args.get("dni", "").strip()
    tipo_comida_value = request.args.get("tipo_comida", "").strip()
    if not dni.isdigit() or not 7 <= len(dni) <= 8:
        return jsonify({"error": "El DNI debe tener 7 u 8 dígitos."}), 400

    try:
        tipo_comida = TipoComida(tipo_comida_value)
    except ValueError:
        return jsonify({"error": "El tipo de comida seleccionado no es válido."}), 400

    try:
        solicitud = DeliveryService.validate_meal(dni, tipo_comida)
    except AmbiguousAuthorizedMealError as error:
        return jsonify({"error": str(error)}), 400

    if solicitud is None:
        return jsonify({
            "error": f"El DNI {dni} no posee autorización vigente para esa comida."
        }), 404
    if solicitud.estado == EstadoSolicitud.ENTREGADA:
        return jsonify({"error": f"La comida de {dni} ya fue entregada."}), 409

    return jsonify({
        "person_id": dni,
        "tipo_comida": tipo_comida.value,
        "tipo_menu": solicitud.tipoMenu.tipo.value,
    }), 200


@delivery_bp.route('/<int:delivery_id>', methods=['GET'])
@permission_required('listar_entregas_detalle')
def get_delivery(delivery_id):
    """Obtiene el detalle de una entrega para los roles autorizados."""
    user_id = session.get("user_id")
    if user_id is None:
        error_payload = {"error": "Usuario no autenticado.", "status": 401}
        print(f"[API CONSOLE LOG] 401 Unauthorized: {error_payload}")
        flash("Debés iniciar sesión para registrar entregas.", "warning")
        return redirect(url_for("auth.login_form"))

    detalle = DeliveryService.get_delivery_detail(delivery_id)
    if detalle is None:
        error_payload = {"error": "Entrega no encontrada.", "status": 404}
        print(f"[API CONSOLE LOG] 404 Not Found: {error_payload}")
        flash(error_payload["error"], "warning")
        return jsonify(error_payload), 404

    success_payload = {"message": "Detalle de entrega obtenido exitosamente.", "status": 200}
    print(f"[API CONSOLE LOG] 200 OK: {success_payload}")
    return jsonify(asdict(detalle)), 200

@delivery_bp.route('/summary',methods=['GET'])
@permission_required('ver_resumen_entregas')
def summary():
    """Muestra el resumen de solicitudes autorizadas y entregas realizadas."""
    user_id = session.get("user_id")
    if user_id is None:
        error_payload = {"error": "Usuario no autenticado.", "status": 401}
        print(f"[API CONSOLE LOG] 401 Unauthorized (UI redirect: 302 Found): {error_payload}")
        flash("Debés iniciar sesión para ver el resumen de entregas.", "warning")
        return redirect(url_for("auth.login_form"))

    fecha_solicitada = request.args.get("fecha")
    filters = {
        "fecha": (
            fecha_solicitada.strip()
            if fecha_solicitada is not None
            else date.today().isoformat()
        ),
        "tipo_comida": request.args.get("tipo_comida", "").strip(),
        "sector": request.args.get("sector", "").strip(),
    }
    resumen = []

    try:
        resumen = DeliveryService.get_delivery_summary(filters)
        sectores = DeliveryService.get_delivery_sectors()
    except ValueError as exception:
        error_payload = {"error": str(exception), "status": 400}
        print(f"[API CONSOLE LOG] 400 Bad Request (UI redirect: 302 Found): {error_payload}")
        flash(error_payload["error"], "danger")
        return redirect(url_for("deliveries.summary"))

    response = render_template(
        "deliveries/summary.html",
        resumen=resumen,
        filters=filters,
        sectores=sectores,
        tipos_comida=[tipo.value for tipo in TipoComida],
    )
    success_payload = {
        "message": "Resumen de entregas obtenido exitosamente.",
        "status": 200,
    }
    print(f"[API CONSOLE LOG] 200 OK: {success_payload}")
    return response, 200