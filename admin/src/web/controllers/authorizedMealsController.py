from flask import Blueprint, flash, render_template, request, session, redirect, url_for
from datetime import date
from src.core.enums.tipoComida_enum import TipoComida
from src.core.services.authorizedMealsService import MealsService
from src.web.handlers.permisos import permission_required
from src.web.handlers.pagination import parse_page_size

meals_bp = Blueprint('meals', __name__, url_prefix='/api/authorized-meals')

@meals_bp.route('/', methods=['GET'], strict_slashes=False)
@permission_required('ver_comidas_autorizadas')
def index():
    """Muestra las solicitudes autorizadas o entregadas que coinciden con los filtros."""
    if session.get("user_id") is None:
        error_payload = {"error": "Debés iniciar sesión para ver las solicitudes autorizadas.", "status": 401}
        print(f"[API CONSOLE LOG] 401 Unauthorized (UI redirect: 302 Found): {error_payload}")
        flash(error_payload["error"], "warning")
        return redirect(url_for("auth.login_form"))

    page = max(request.args.get("page", 1, type=int), 1)
    per_page = parse_page_size(request.args.get("per_page", 25))
    filters = {
        "fecha": request.args.get(
            "fecha", request.args.get("fecha_autorizada", "")
        ).strip(),
        "dni": request.args.get("dni", "").strip(),
        "nombre_apellido": request.args.get(
            "nombre_apellido", request.args.get("nya", "")
        ).strip(),
        "sector": request.args.get(
            "sector", request.args.get("sector_id", "")
        ).strip(),
        "tipo_comida": request.args.get("tipo_comida", "").strip(),
    }

    try:
        resultado = MealsService.get_paginated_meals(
            page=page,
            per_page=per_page,
            filters=filters,
        )
        sectores = MealsService.get_sectors()
    except ValueError as exception:
        error_payload = {"error": str(exception), "status": 400}
        print(f"[API CONSOLE LOG] 400 Bad Request (UI redirect: 302 Found): {error_payload}")
        flash(error_payload["error"], "danger")
        return redirect(url_for("meals.index", fecha=date.today().isoformat()))

    response = render_template(
        "authorizedMeals/authorized_meals.html",
        comidas=resultado["solicitudesComida"],
        pagination=resultado,
        filters=filters,
        sectores=sectores,
        tipos_comida=[tipo.value for tipo in TipoComida],
        per_page=per_page,
        query_args={
            "fecha": filters["fecha"],
            "dni": filters["dni"],
            "nya": filters["nombre_apellido"],
            "sector": filters["sector"],
            "tipo_comida": filters["tipo_comida"],
        },
    )
    success_payload = {"message": "Solicitudes autorizadas cargadas con éxito.","status": 200,}
    print(f"[API CONSOLE LOG] 200 OK: {success_payload}")
    return response, 200

@meals_bp.route('/<string:dni>', methods=['GET'])
@permission_required('ver_comidas_autorizadas_persona')
def by_person(dni):
    """Muestra las solicitudes autorizadas de una persona para una fecha."""
    if session.get("user_id") is None:
        error_payload = {"error": "Debés iniciar sesión para ver las solicitudes autorizadas.", "status": 401}
        print(f"[API CONSOLE LOG] 401 Unauthorized (UI redirect: 302 Found): {error_payload}")
        flash(error_payload["error"], "warning")
        return redirect(url_for("auth.login_form"))

    try:
        resultado = MealsService.get_meals_by_id(
            dni,
            request.args.get("fecha", "").strip(),
        )
    except ValueError as error:
        error_payload = {"error": str(error), "status": 400}
        print(f"[API CONSOLE LOG] 400 Bad Request (UI redirect: 302 Found): {error_payload}")
        flash(error_payload["error"], "danger")
        return redirect(url_for("meals.index", fecha=date.today().isoformat()))

    if resultado is None:
        error_payload = {"error": f"No existe una persona registrada con DNI {dni}.","status": 404,}
        print(f"[API CONSOLE LOG] 404 Not Found (UI redirect: 302 Found): {error_payload}")
        flash(error_payload["error"], "warning")
        return redirect(url_for("meals.index", fecha=date.today().isoformat()))

    response = render_template(
        "authorizedMeals/person_meals.html",
        persona=resultado["persona"],
        fecha=resultado["fecha"],
        comidas=resultado["solicitudes"],
    )
    success_payload = {"message": f"Solicitudes autorizadas de la persona {dni} cargadas con éxito.","status": 200,}
    print(f"[API CONSOLE LOG] 200 OK: {success_payload}")
    return response, 200