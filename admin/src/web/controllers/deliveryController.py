from flask import Blueprint, render_template, request, redirect, url_for, flash, session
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
from src.core.DTOs.delivery_dto import (
    PersonaEntregaDTO,
    RegistrarEntregasDTO,
    ResponsableEntregaDTO,
)
from src.core.enums.solicitud_enum import EstadoSolicitud
from src.core.enums.tipoComida_enum import TipoComida
from src.web.handlers.permisos import permission_required
from src.web.handlers.pagination import parse_page_size

delivery_bp = Blueprint('deliveries', __name__, url_prefix='/api/deliveries')

## ! Funcion para obtener la lista de personas y sus comidas desde el formulario de registro de entregas

def _registration_people_from_form(form):
    person_ids = form.getlist("person_id")
    meal_types = form.getlist("tipo_comida")
    menu_types = form.getlist("tipo_menu")
    if not (len(person_ids) == len(meal_types) == len(menu_types)):
        raise ValueError("Los datos de las comidas están incompletos.")

    return [
        {
            "person_id": person_id,
            "tipo_comida": meal_type,
            "tipo_menu": menu_type,
        }
        for person_id, meal_type, menu_type in zip(
            person_ids, meal_types, menu_types
        )
    ]


## ! Funcion para realizar el render_template del listado de solicitudes de comida por entregar

def _render_registration_form(people=None, form=None, status=200):
    form = form or {}
    return render_template(
        "deliveries/register_deliveries.html",
        people=people or [],
        selected_responsible=form.get("responsable_person_id", ""),
        responsible_dni=form.get("responsable_dni", ""),
        responsible_name=form.get("responsable_nombre", ""),
        responsible_surname=form.get("responsable_apellido", ""),
        new_person_dni=form.get("nuevo_dni", ""),
        new_meal_type=form.get("nueva_tipo_comida", "Desayuno"),
    ), status


@delivery_bp.route('/', methods=['GET'])
@permission_required('listar_entregas')
def list_deliveries():
    """Listar las entregas con filtros y paginación (máximo 25 por pág.)"""
    if session.get("user_id") is None:
        error_payload = {"error": "Usuario no autenticado.", "status": 401}
        print(f"[API CONSOLE LOG] 401 Unauthorized: {error_payload}")
        flash("Debés iniciar sesión para ver las entregas.", "warning")
        return redirect(url_for("auth.login_form")),401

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
        return redirect(url_for("deliveries.list_deliveries")),400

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
        return redirect(url_for("auth.login_form")),401

    success_payload = {"message": "Formulario de registro de entregas obtenido.", "status": 200}
    print(f"[API CONSOLE LOG] 200 OK: {success_payload}")
    return _render_registration_form(),200


@delivery_bp.route('/register/add', methods=['POST'])
@permission_required('registrar_entregas_agregar')
def add_delivery_to_registration():
    added_person = False
    try:
        people = _registration_people_from_form(request.form)
        dni = request.form.get("nuevo_dni", "").strip()
        try:
            tipo_comida = TipoComida(request.form.get("nueva_tipo_comida", ""))
        except ValueError:
            raise InvalidMealTypeError(dni)

        if not dni.isascii() or not dni.isdigit() or not 7 <= len(dni) <= 8:
            raise InvalidPersonDNIError(dni)

        solicitud = DeliveryService.validate_meal(dni, tipo_comida)
        if solicitud is None:
            raise MealNotAuthorizedError(dni)
        if solicitud.estado == EstadoSolicitud.ENTREGADA:
            raise MealAlreadyDeliveredError(dni)

        people.append({
            "person_id": dni,
            "tipo_comida": tipo_comida.value,
            "tipo_menu": solicitud.tipoMenu.tipo.value,
        })
        added_person = True

    except MealNotAuthorizedError as error:
        error_payload = {"error": "La persona no posee autorización vigente para esa comida.","status": 422,}
        print(f"[API CONSOLE LOG] 422 Unprocessable Entity (UI render: 200 OK): {error_payload}")
        flash(f"El DNI {error.dni} no posee autorización vigente para esa comida.", "warning")

    except MealAlreadyDeliveredError as error:
        error_payload = {"error": "La comida ya fue entregada o está duplicada.","status": 409,}
        print(f"[API CONSOLE LOG] 409 Conflict (UI render: 200 OK): {error_payload}")
        flash(f"La comida de {error.dni} ya fue entregada.", "warning")

    except (InvalidPersonDNIError, InvalidMealTypeError) as error:
        if isinstance(error, InvalidPersonDNIError):
            message = f"El DNI de la persona {error.dni} no es válido."
            error_payload = {"error": "El DNI de la persona no es válido.", "status": 400}
        else:
            message = f"Tipo de comida inválido para {error.dni}."
            error_payload = {"error": "El tipo de comida no es válido.", "status": 400}
        print(f"[API CONSOLE LOG] 400 Bad Request (UI render: 200 OK): {error_payload}")
        flash(message, "warning")

    except AmbiguousAuthorizedMealError as error:
        error_payload = {"error": "Hay más de una solicitud autorizada para esa comida.","status": 400,}
        print(f"[API CONSOLE LOG] 400 Bad Request (UI render: 200 OK): {error_payload}")
        flash(str(error), "warning")

    except ValueError as error:
        error_payload = {"error": str(error), "status": 400}
        print(f"[API CONSOLE LOG] 400 Bad Request (UI render: 200 OK): {error_payload}")
        flash(str(error), "danger")
        people = []

    if added_person:
        success_payload = {"message": "Solicitud agregada al listado para entregar.","status": 200,"total_solicitudes": len(people),}
        print(f"[API CONSOLE LOG] 200 OK: {success_payload}")

    form_data = request.form.copy()
    if added_person:
        form_data["nuevo_dni"] = ""
    return _render_registration_form(people=people,form=form_data,), 200


@delivery_bp.route('/register/submit', methods=['POST'])
@permission_required('registrar_entregas')
def register_delivery():
    """Registra las comidas autorizadas enviadas mediante el formulario."""

    user_id = session.get("user_id")
    if user_id is None:
        error_payload = {"error": "Usuario no autenticado.", "status": 401}
        print(f"[API CONSOLE LOG] 401 Unauthorized: {error_payload}")
        flash("Debés iniciar sesión para registrar entregas.", "warning")
        return redirect(url_for("auth.login_form")),401

    submitted_people = []
    try:
        submitted_people = _registration_people_from_form(request.form)
        personas = [
            PersonaEntregaDTO(
                person_id=person["person_id"],
                tipo_comida=person["tipo_comida"],
            )
            for person in submitted_people
        ]

        selected_responsible = request.form.get("responsable_person_id")
        responsable = None
        if selected_responsible == "third_party":
            responsable = ResponsableEntregaDTO(
                dni=request.form.get("responsable_dni"),
                nombre=request.form.get("responsable_nombre"),
                apellido=request.form.get("responsable_apellido"),
            )
        elif selected_responsible:
            responsable = ResponsableEntregaDTO(person_id=selected_responsible)

        registro_dto = RegistrarEntregasDTO(
            personas=personas,
            responsable=responsable,
        )
        DeliveryService.register_deliveries(user_id, registro_dto)

    except (TypeError, ValueError) as error:
        error_payload = {"error": str(error) or "Los datos enviados no son válidos.", "status": 400}
        print(f"[API CONSOLE LOG] 400 Bad Request: {error_payload}")
        flash(str(error) or "Los datos enviados no son válidos.", "danger")
        return _render_registration_form(submitted_people, request.form, 400)

    except MealNotAuthorizedError as error:
        error_payload = {"error": f"El DNI {error.dni} no posee autorización vigente para esa comida.","status": 400,}
        print(f"[API CONSOLE LOG] 400 Bad Request: {error_payload}")
        flash(error_payload["error"], "warning")
        return _render_registration_form(submitted_people, request.form, 400)

    except MealAlreadyDeliveredError as error:
        error_payload = {"error": f"La comida de {error.dni} ya fue entregada o está duplicada.","status": 409,}
        print(f"[API CONSOLE LOG] 409 Conflict: {error_payload}")
        flash(error_payload["error"], "warning")
        return _render_registration_form(submitted_people, request.form, 409)

    except InvalidMealTypeError as error:
        error_payload = {"error": f"Tipo de comida inválido para {error.dni}.","status": 400,}
        print(f"[API CONSOLE LOG] 400 Bad Request: {error_payload}")
        flash(error_payload["error"], "warning")
        return _render_registration_form(submitted_people, request.form, 400)

    except InvalidPersonDNIError as error:
        error_payload = {"error": f"El DNI de la persona {error.dni} no es válido.", "status": 400}
        print(f"[API CONSOLE LOG] 400 Bad Request: {error_payload}")
        flash(error_payload["error"], "warning")
        return _render_registration_form(submitted_people, request.form, 400)

    except (InvalidResponsibleError, AmbiguousAuthorizedMealError) as error:
        print(f"[API CONSOLE LOG] 400 Bad Request: {str(error)}")
        flash(str(error), "warning")
        return _render_registration_form(submitted_people, request.form, 400)

    success_payload = {"message": "Entregas registradas exitosamente.","status": 302,"total_entregas": len(submitted_people),}
    print(f"[API CONSOLE LOG] 302 Found (redirect after success): {success_payload}")
    flash(success_payload["message"], "success")
    return redirect(url_for("deliveries.register_deliveries_page")),302


@delivery_bp.route('/<int:delivery_id>', methods=['GET'])
@permission_required('listar_entregas_detalle')
def get_delivery(delivery_id):
    """Obtiene el detalle de una entrega para los roles autorizados."""
    user_id = session.get("user_id")
    if user_id is None:
        error_payload = {"error": "Usuario no autenticado.", "status": 401}
        print(f"[API CONSOLE LOG] 401 Unauthorized: {error_payload}")
        flash("Debés iniciar sesión para registrar entregas.", "warning")
        return redirect(url_for("auth.login_form")),401

    detalle = DeliveryService.get_delivery_detail(delivery_id)
    if detalle is None:
        error_payload = {"error": "Entrega no encontrada.", "status": 404}
        print(f"[API CONSOLE LOG] 404 Not Found (UI redirect: 302 Found): {error_payload}")
        flash(error_payload["error"], "warning")
        return redirect(url_for("deliveries.list_deliveries")),404

    success_payload = {"message": "Detalle de entrega obtenido exitosamente.", "status": 200}
    print(f"[API CONSOLE LOG] 200 OK: {success_payload}")
    return render_template("deliveries/detail.html", detalle=detalle), 200

@delivery_bp.route('/summary',methods=['GET'])
@permission_required('ver_resumen_entregas')
def summary():
    """Muestra el resumen de solicitudes autorizadas y entregas realizadas."""
    user_id = session.get("user_id")
    if user_id is None:
        error_payload = {"error": "Usuario no autenticado.", "status": 401}
        print(f"[API CONSOLE LOG] 401 Unauthorized (UI redirect: 302 Found): {error_payload}")
        flash("Debés iniciar sesión para ver el resumen de entregas.", "warning")
        return redirect(url_for("auth.login_form")),401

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
        return redirect(url_for("deliveries.summary")),400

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