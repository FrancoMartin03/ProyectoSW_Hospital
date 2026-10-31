from flask import Blueprint, jsonify, request
from http import HTTPStatus
from src.core.enums.tipoComida_enum import TipoComida
from src.core.services.authorizedMealsService import MealsService
from src.web.handlers.pagination import parse_page_size
from src.web.handlers.permisos import permission_required
from .decorators import token_required


meals_api_bp = Blueprint("meals_api", __name__, url_prefix="/api/authorized-meals")


@meals_api_bp.route("/", methods=["GET"], strict_slashes=False)
@token_required
@permission_required("ver_comidas_autorizadas")
def index():
    """Devuelve solicitudes autorizadas o entregadas que coinciden con los filtros."""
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
        return jsonify({"error": str(exception)}), HTTPStatus.BAD_REQUEST

    return jsonify({
        "comidas": resultado["solicitudesComida"],
        "pagination": {
            "total": resultado["total"],
            "pages": resultado["pages"],
            "current_page": resultado["current_page"],
            "per_page": resultado["per_page"],
        },
        "filters": filters,
        "sectores": [
            {"sector_id": sector.sector_id, "nombre": sector.nombre}
            for sector in sectores
        ],
        "tipos_comida": [tipo.value for tipo in TipoComida],
    }), HTTPStatus.OK


@meals_api_bp.route("/<string:dni>", methods=["GET"])
@token_required
@permission_required("ver_comidas_autorizadas_persona")
def by_person(dni):
    """Devuelve las solicitudes autorizadas de una persona para una fecha."""
    try:
        resultado = MealsService.get_meals_by_id(
            dni,
            request.args.get("fecha", "").strip(),
        )
    except ValueError as error:
        return jsonify({"error": str(error)}), HTTPStatus.BAD_REQUEST

    if resultado is None:
        return jsonify({"error": f"No existe una persona registrada con DNI {dni}."}), HTTPStatus.NOT_FOUND

    persona = resultado["persona"]
    return jsonify({
        "persona": {
            "dni": persona.dni,
            "nombre_completo": persona.nombreCompleto,
        },
        "fecha": resultado["fecha"],
        "comidas": resultado["solicitudes"],
    }), HTTPStatus.OK
