from flask import Blueprint, g, jsonify, request
from http import HTTPStatus
from src.core.enums.tipoComida_enum import TipoComida
from src.core.services.authorizedMealsService import MealsService
from src.web.handlers.csv import responder_csv
from src.web.handlers.pagination import parse_page_size
from .decorators import token_required, permission_required


meals_api_bp = Blueprint("meals_api", __name__, url_prefix="/api/auth-meals")

CSV_HEADERS = [
    "Fecha",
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
        group_key = (meal["dni"], meal["fecha"])
        person = grouped_meals.setdefault(
            group_key,
            {
                "fecha": meal["fecha"],
                "nombre_apellido": meal["nombre_apellido"],
                "sector": meal["sector"],
                "comidas": {},
                "tipos_menu": [],
            },
        )
        if meal["estado_solicitud"] == "Rechazada":
            meal_status = "Rechazada"
        else:
            meal_status = "Entregada" if meal["entregada"] else "Pendiente"
        person["comidas"].setdefault(meal["tipo_comida"], meal_status)
        if meal["tipo_menu"] not in person["tipos_menu"]:
            person["tipos_menu"].append(meal["tipo_menu"])

    return [
        [
            person["fecha"],
            person["nombre_apellido"],
            dni,
            person["sector"],
            *(
                person["comidas"].get(meal_type, "No Solicitada")
                for meal_type in meal_types
            ),
            ", ".join(person["tipos_menu"]),
        ]
        for (dni, _fecha), person in grouped_meals.items()
    ]


@meals_api_bp.route("/", methods=["GET"], strict_slashes=False)
@token_required
@permission_required("authmeals_index")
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

    if formato == "csv":
        csv_filters = {
            **filters,
            "fecha_desde": request.args.get("fecha_desde", "").strip(),
            "fecha_hasta": request.args.get("fecha_hasta", "").strip(),
            "tipo_menu": request.args.get("tipo_menu", "").strip(),
            "condicion": request.args.get("condicion", "").strip(),
            "estado": request.args.get("estado", "").strip(),
            "include_rejected": (
                request.args.get("include_rejected", "").strip().lower() == "true"
            ),
        }
        has_period = bool(csv_filters["fecha_desde"] or csv_filters["fecha_hasta"])
        if has_period and (not csv_filters["fecha_desde"] or not csv_filters["fecha_hasta"]):
            return jsonify({
                "error": "Se deben especificar ambas fechas del período."
            }), HTTPStatus.BAD_REQUEST
        if not filters["fecha"] and not (
            csv_filters["fecha_desde"] and csv_filters["fecha_hasta"]
        ):
            return jsonify({
                "error": "Se debe especificar una fecha o un período para exportar las comidas autorizadas."
            }), HTTPStatus.BAD_REQUEST

        try:
            comidas = MealsService.get_all_meals(filters=csv_filters)
        except ValueError as exception:
            return jsonify({"error": str(exception)}), HTTPStatus.BAD_REQUEST

        return responder_csv(
            _build_csv_rows(comidas),
            CSV_HEADERS,
            "comidas_autorizadas.csv",
        )

    if not filters["fecha"]:
        return jsonify({
            "error": "Se debe especificar obligatoriamente la fecha de autorizacion."
        }), HTTPStatus.BAD_REQUEST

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
@permission_required("authmeals_index_detail")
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
