"""API JSON del módulo de Autorización para el portal.

Solo traduce HTTP: valida los filtros de la URL, revisa que el cuerpo sea un objeto JSON y llama
al mismo AuthorizationService que usan las vistas Jinja. Los errores (AppError) los convierte en
JSON registrar_errores_api; por eso los endpoints no tienen try/except.
"""
from http import HTTPStatus

from flask import Blueprint, g, jsonify, request

from src.core.excepciones.excepciones import ValidationError
from src.core.services.authorizationService import AuthorizationService
from src.core.validators.authorization_validator import validar_filtros_fechas, validar_filtros_listado
from src.web.api.decorators import permission_required, token_required
from src.web.handlers.api_errors import registrar_errores_api

authorizations_api_bp = Blueprint("authorizations_api", __name__, url_prefix="/api")
registrar_errores_api(authorizations_api_bp)


def _cuerpo_json() -> dict:
    """Devuelve el cuerpo del request si es un objeto JSON con datos; si no, lanza ValidationError."""
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict) or not payload:
        raise ValidationError("El cuerpo debe ser un JSON.")
    return payload


def _validar(validator) -> dict:
    """Aplica un validator a los parámetros de la URL y lanza ValidationError si hay errores."""
    datos, errores = validator(request.args.to_dict())
    if errores:
        raise ValidationError("Datos inválidos.", campos=errores)
    return datos


@authorizations_api_bp.get("/authorizations")
@token_required
@permission_required("authorization_index")
def list_authorizations():
    """Lista los pedidos con filtros, paginación y totales pedidos y autorizados."""
    datos = _validar(validar_filtros_listado)
    resultado = AuthorizationService.get_paginated_requests(
        page=datos["page"], per_page=datos["per_page"], filters=datos
    )
    # Mismo formato de paginación que la API de Personal.
    return jsonify({
        "total": resultado["total"],
        "pages": resultado["total_pages"],
        "current_page": resultado["page"],
        "authorizations": resultado["items"],
    }), HTTPStatus.OK


@authorizations_api_bp.get("/authorizations/<int:request_id>")
@token_required
@permission_required("authorization_show")
def get_authorization(request_id):
    """Detalle de un pedido con sus solicitudes, totales y acciones permitidas."""
    return jsonify(AuthorizationService.get_request_detail(request_id)), HTTPStatus.OK


@authorizations_api_bp.put("/authorizations/<int:request_id>")
@token_required
@permission_required("authorization_update")
def authorize_request(request_id):
    """Autoriza o corrige las solicitudes del pedido. Devuelve el detalle actualizado."""
    detalle = AuthorizationService.authorize_request(request_id, g.user.user_id, _cuerpo_json())
    return jsonify(detalle), HTTPStatus.OK


@authorizations_api_bp.post("/authorizations/<int:request_id>/reject")
@token_required
@permission_required("authorization_reject")
def reject_request(request_id):
    """Rechaza un pedido confirmado con motivo. Devuelve el detalle actualizado."""
    detalle = AuthorizationService.reject_request(request_id, g.user.user_id, _cuerpo_json())
    return jsonify(detalle), HTTPStatus.OK


@authorizations_api_bp.get("/authorization-dates")
@token_required
@permission_required("authorization_dates_index")
def get_authorization_dates():
    """Cantidad de pedidos por estado en cada fecha del rango, para el calendario."""
    datos = _validar(validar_filtros_fechas)
    return jsonify(AuthorizationService.get_request_dates(datos)), HTTPStatus.OK


@authorizations_api_bp.post("/resident-lunches")
@token_required
@permission_required("resident_lunch_new")
def generate_resident_lunches():
    """Genera los almuerzos autorizados de los residentes activos para un rango de fechas."""
    resultado = AuthorizationService.generate_resident_lunches(g.user.user_id, _cuerpo_json())
    return jsonify(resultado), HTTPStatus.CREATED
