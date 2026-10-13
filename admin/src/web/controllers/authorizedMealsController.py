from flask import Blueprint, render_template, request
from src.core.enums.tipoComida_enum import TipoComida
from src.core.services.authorizedMealsService import MealsService
from src.web.handlers.permisos import permission_required

meals_bp = Blueprint('meals', __name__, url_prefix='/api/authorized-meals')

@meals_bp.route('/', methods=['GET'], strict_slashes=False)
@permission_required('ver_comidas_autorizadas')
def index():
    """Muestra las solicitudes autorizadas o entregadas que coinciden con los filtros."""
    page = max(request.args.get("page", 1, type=int), 1)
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
            per_page=25,
            filters=filters,
        )
    except ValueError as exception:
        resultado = {
            "total": 0,
            "pages": 1,
            "current_page": page,
            "per_page": 25,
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
    )
    return response, 400 if error else 200

@meals_bp.route('/<int:person_id>',methods=['GET'])
def by_person(person_id):
    """Listar meals autorizadas para person_id"""
