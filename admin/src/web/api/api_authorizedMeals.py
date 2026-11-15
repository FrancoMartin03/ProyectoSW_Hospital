from flask import Blueprint, g, jsonify, request
from http import HTTPStatus
from src.core.enums.tipoComida_enum import TipoComida
from src.core.services.authorizedMealsService import MealsService
from src.web.handlers.csv import responder_csv
from src.web.handlers.pagination import parse_page_size
from .decorators import token_required, permission_required


meals_api_bp = Blueprint("meals_api", __name__, url_prefix="/api/auth-meals")

CSV_HEADERS = [
    "Apellido y nombre",
    "DNI",
    "Sector",
    "Desayuno",
    "Almuerzo",
    "Merienda",
    "Cena",
    "Tipo de menú",
]


def _build_csv_rows(meals):
    grouped_meals = {}
    meal_types = [meal_type.value for meal_type in TipoComida]

    for meal in meals:
        person = grouped_meals.setdefault(
            meal["dni"],
            {
                "nombre_apellido": meal["nombre_apellido"],
                "sector": meal["sector"],
                "comidas": {},
                "tipos_menu": [],
            },
        )
        person["comidas"].setdefault(
            meal["tipo_comida"],
            "Entregada" if meal["entregada"] else "Pendiente",
        )
        if meal["tipo_menu"] not in person["tipos_menu"]:
            person["tipos_menu"].append(meal["tipo_menu"])

    return [
        [
            person["nombre_apellido"],
            dni,
            person["sector"],
            *(person["comidas"].get(meal_type, "") for meal_type in meal_types),
            ", ".join(person["tipos_menu"]),
        ]
        for dni, person in grouped_meals.items()
    ]


@meals_api_bp.route("/", methods=["GET"], strict_slashes=False)
@token_required
@permission_required("ver_comidas_autorizadas")
def index():
    """Devuelve solicitudes autorizadas o entregadas que coinciden con los filtros."""
    formato = request.args.get("formato", "").strip().lower()
    if formato and formato != "csv":
        return (
            jsonify({"error": "El formato solicitado no es válido. El único formato disponible es csv."}),
            HTTPStatus.BAD_REQUEST,
        )

    if formato == "csv":
        role = getattr(getattr(g.user, "rol", None), "nombre", None)
        if role != "Servicio de Alimentación":
            return jsonify({
                "error": "Solo los usuarios con rol Servicio de Alimentación pueden exportar las comidas autorizadas."
            }), HTTPStatus.FORBIDDEN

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

    if not filters["fecha"]:
        return jsonify({
            "error": "Se debe especificar obligatoriamente la fecha de autorizacion."
        }), HTTPStatus.BAD_REQUEST

    if formato == "csv":
        try:
            comidas = MealsService.get_all_meals(filters=filters)
        except ValueError as exception:
            return jsonify({"error": str(exception)}), HTTPStatus.BAD_REQUEST

        return responder_csv(
            _build_csv_rows(comidas),
            CSV_HEADERS,
            "comidas_autorizadas.csv",
        )

    page = max(request.args.get("page", 1, type=int), 1)
    per_page = parse_page_size(request.args.get("per_page", 25))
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
