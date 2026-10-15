from dataclasses import asdict

from flask import Blueprint, jsonify, render_template, request, session

from src.core.services.authorizationService import AuthorizationService
from src.web.handlers.permisos import permission_required
from src.web.handlers.pagination import parse_page_size


authorizations_bp = Blueprint("authorizations", __name__, url_prefix="/api/v1/authorizations")


def _authorization_to_dict(authorization):
    return asdict(authorization)

@authorizations_bp.route("/", methods=["GET"])
@permission_required("autorizar_pedidos")
def list_authorizations():
    """Lista los pedidos y acepta filtros por query string."""
    page = request.args.get("page", 1, type=int)
    per_page = parse_page_size(request.args.get("per_page", 25))
    filters = {
        "fecha_desde": request.args.get("fecha_desde", ""),
        "fecha_hasta": request.args.get("fecha_hasta", ""),
        "sector": request.args.get("sector", ""),
        "tipo_comida": request.args.get("tipo_comida", ""),
        "tipo_menu": request.args.get("tipo_menu", ""),
        "estado": request.args.get("estado", ""),
    }

    try:
        resultado = AuthorizationService.get_paginated_requests(
            page=page, per_page=per_page, filters=filters
        )
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400

    return render_template(
        "authorizations/authorization.html",
        pedidos=resultado["authorizations"],
        pagination=resultado["pagination"],
        filters=filters,
        per_page=per_page,
        query_args=filters,
    )


@authorizations_bp.route("/<int:request_id>", methods=["GET"])
@permission_required("autorizar_pedidos")
def get_authorization_detail(request_id):
    """Devuelve el DTO de detalle de un pedido en JSON."""
    try:
        detalle = AuthorizationService.get_request_detail(request_id)
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 404

    return jsonify(asdict(detalle))


@authorizations_bp.route("/<int:request_id>", methods=["PUT"])
@permission_required("autorizar_pedidos")
def authorize_request(request_id):
    """Autoriza o rechaza solicitudes según las decisiones del JSON."""
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not isinstance(data.get("decisions"), list):
        return jsonify({"error": "Se requiere un JSON con una lista 'decisions'."}), 400

    user_id = session.get("user_id")
    if user_id is None:
        return jsonify({"error": "Debés iniciar sesión para autorizar pedidos."}), 401

    try:
        resultado = AuthorizationService.authorize_request(request_id, user_id, data["decisions"])
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    return jsonify(_authorization_to_dict(resultado)), 200


@authorizations_bp.route("/<int:request_id>/reject", methods=["POST"])
@permission_required("autorizar_pedidos")
def reject_request(request_id):
    """Rechaza todas las solicitudes del pedido."""
    user_id = session.get("user_id")
    if user_id is None:
        return jsonify({"error": "Debés iniciar sesión para rechazar pedidos."}), 401

    try:
        resultado = AuthorizationService.reject_request(request_id, user_id)
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    return jsonify(_authorization_to_dict(resultado)), 200
