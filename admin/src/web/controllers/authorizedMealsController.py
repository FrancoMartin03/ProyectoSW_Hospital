from flask import Blueprint, render_template, request, session, redirect, url_for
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

    error = None
    try:
        resultado = MealsService.get_paginated_meals(
            page=page,
            per_page=per_page,
            filters=filters,
        )
    except ValueError as exception:
        resultado = {
            "total": 0,
            "pages": 1,
            "current_page": page,
            "per_page": per_page,
            "solicitudesComida": [],
        }
        error = str(exception)

    response = render_template(
        "authorizedMeals/authorized_meals.html",
        comidas=resultado["solicitudesComida"],
        pagination=resultado,
        filters=filters,
        sectores=MealsService.get_sectors(),
        tipos_comida=[tipo.value for tipo in TipoComida],
        error=error,
        per_page=per_page,
        query_args={
            "fecha": filters["fecha"],
            "dni": filters["dni"],
            "nya": filters["nombre_apellido"],
            "sector": filters["sector"],
            "tipo_comida": filters["tipo_comida"],
        },
    )
    return response, 400 if error else 200

@meals_bp.route('/<string:dni>', methods=['GET'])
@permission_required('ver_comidas_autorizadas')
def by_person(dni):
    """Muestra las solicitudes autorizadas de una persona para una fecha."""
    if session.get("user_id") is None:
        return redirect(url_for("auth.login_form"))

    try:
        resultado = MealsService.get_meals_by_id(
            dni,
            request.args.get("fecha", "").strip(),
        )
    except ValueError as error:
        return render_template(
            "authorizedMeals/person_meals.html",
            persona=None,
            fecha=request.args.get("fecha", ""),
            comidas=[],
            error=str(error),
            error_title="No se pudieron cargar las solicitudes",
        ), 400

    if resultado is None:
        return render_template(
            "authorizedMeals/person_meals.html",
            persona=None,
            fecha="",
            comidas=[],
            error=f"No existe una persona registrada con DNI {dni}.",
            error_title="Persona no encontrada",
        ), 404

    return render_template(
        "authorizedMeals/person_meals.html",
        persona=resultado["persona"],
        fecha=resultado["fecha"],
        comidas=resultado["solicitudes"],
        error=None,
    )