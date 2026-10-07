from flask import Blueprint, jsonify, render_template, request, session

from src.core.services.authorizationService import AuthorizationService


authorizations_bp = Blueprint("authorizations", __name__, url_prefix="/api/v1/authorizations")


def _authorization_to_dict(authorization):
    return {
        "resultado": authorization.resultado,
        "fecha_hora": authorization.fechahora,
        "nombre_usuario": authorization.nombre_usuario,
        "pedido_id": authorization.pedido_id,
        "estado_pedido": authorization.estado_pedido,
        "total_solicitudes": authorization.total_solicitudes,
        "total_autorizadas": authorization.total_autorizadas,
        "solicitudes_autorizadas": [
            {
                "solicitud_id": solicitud.solicitud_id,
                "persona_dni": solicitud.persona_dni,
                "persona_nombre": solicitud.persona_nombre,
                "menu_nombre": solicitud.menu_nombre,
                "tipo_menu_nombre": solicitud.tipo_menu_nombre,
                "condicion": solicitud.condicion,
                "autorizada": solicitud.autorizada,
            }
            for solicitud in authorization.solicitudes_autorizadas
        ],
    }


@authorizations_bp.route("/", methods=["GET"])
def list_authorizations():
    """Lista los pedidos y acepta filtros por query string."""
    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 25, type=int)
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
    )


@authorizations_bp.route("/<int:request_id>", methods=["GET"])
def get_authorization_detail(request_id):
    """Devuelve un pedido y sus solicitudes en JSON."""
    pedido = AuthorizationService.get_request_detail(request_id)
    if pedido is None:
        return jsonify({"error": "Pedido no encontrado."}), 404

    return jsonify({
        "pedido_id": pedido.pedido_id,
        "fecha": pedido.Fecha.isoformat(),
        "sector": pedido.sector.nombre,
        "estado": pedido.estado.name,
        "solicitudes": [
            {
                "solicitud_id": solicitud.solicitud_id,
                "persona_dni": solicitud.persona_dni,
                "persona": solicitud.persona.nombreCompleto,
                "tipo_comida": solicitud.menu.tipoComida.value,
                "tipo_menu": solicitud.tipoMenu.tipo,
                "condicion": solicitud.condicion.value,
                "autorizada": solicitud.autorizacion_id is not None,
            }
            for solicitud in pedido.solicitudes
        ],
    })


@authorizations_bp.route("/<int:request_id>", methods=["PUT"])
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
