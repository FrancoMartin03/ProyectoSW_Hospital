"""Pantallas del Administrador para autorizar y rechazar pedidos."""
import logging

from flask import (
    Blueprint,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from src.core.excepciones.excepciones import AppError
from src.core.services.authorizationService import AuthorizationService
from src.core.services.userService import UserService
from src.core.validators.authorization_validator import validar_filtros_listado
from src.web.handlers.permisos import permission_required


logger = logging.getLogger(__name__)

# Fuera de /api/: ahí los errores globales (404, 500...) responden JSON y el Administrador necesita la pantalla.
authorizations_bp = Blueprint("authorizations", __name__, url_prefix="/authorizations")


def _flash_error(error: AppError):
    """Muestra el mensaje del error y, si los hay, los mensajes de cada campo."""
    flash(error.mensaje, "danger")
    for mensaje in error.campos.values():
        flash(mensaje, "danger")


def _id_del_formulario(valor: str):
    """Convierte el id a int; si no es numérico lo deja como está para que lo rechace el validator."""
    return int(valor) if valor.isdecimal() else valor


@authorizations_bp.route("/", methods=["GET"])
@permission_required("authorization_index")
def list_authorizations():
    """Lista los pedidos y acepta filtros por query string."""
    filters = {
        "fecha_desde": request.args.get("fecha_desde", ""),
        "fecha_hasta": request.args.get("fecha_hasta", ""),
        "sector_id": request.args.get("sector_id", ""),
        "estado": request.args.get("estado", ""),
    }

    datos, errores = validar_filtros_listado(request.args.to_dict())
    for mensaje in errores.values():
        flash(mensaje, "warning")

    resultado = AuthorizationService.get_paginated_requests(
        page=datos.get("page"), per_page=datos.get("per_page"), filters=datos
    )

    return render_template(
        "authorizations/authorization.html",
        pedidos=resultado["items"],
        pagination=resultado,
        filters=filters,
        sectores=UserService.get_all_sectors(),
        per_page=resultado["per_page"],
        query_args=filters,
    )


@authorizations_bp.route("/<int:request_id>", methods=["GET"])
@permission_required("authorization_show")
def get_authorization_detail(request_id):
    """Muestra el detalle de un pedido con sus solicitudes."""
    filters = {
        "tipo_comida": request.args.get("tipo_comida", ""),
        "tipo_menu": request.args.get("tipo_menu", ""),
    }
    try:
        detalle = AuthorizationService.get_request_detail(request_id)
    except AppError as error:
        _flash_error(error)
        return redirect(url_for("authorizations.list_authorizations"))

    return render_template(
        "authorizations/detail.html",
        detalle=detalle,
        filters=filters,
    )


@authorizations_bp.route("/<int:request_id>", methods=["POST"])
@permission_required("authorization_update")
def authorize_request(request_id):
    """Guarda qué solicitudes del pedido quedan autorizadas."""

    user_id = session.get("user_id")
    
    if user_id is None:
        logger.info("401 al autorizar el pedido %s: usuario no autenticado", request_id)
        return redirect((url_for("auth.login_form")))

    # el checkbox manda solo las marcadas; el hidden "solicitudes" trae todos los ids del pedido
    autorizadas = set(request.form.getlist("autorizadas"))
    payload = {
        "ultima_modificacion": request.form.get("ultima_modificacion"),
        "motivo": request.form.get("motivo"),
        "decisiones": [
            {"solicitud_id": _id_del_formulario(solicitud_id), "autorizada": solicitud_id in autorizadas}
            for solicitud_id in request.form.getlist("solicitudes")
        ],
    }

    try:
        detalle = AuthorizationService.authorize_request(request_id, user_id, payload)
    except AppError as error:
        _flash_error(error)
        return redirect(url_for("authorizations.get_authorization_detail", request_id=request_id))

    if detalle["estado"] == "Autorizado":
        flash("Pedido autorizado correctamente.", "success")
    else:
        flash("Pedido rechazado correctamente.", "success")

    return redirect(url_for("authorizations.get_authorization_detail", request_id=request_id))


@authorizations_bp.route("/<int:request_id>/reject", methods=["POST"])
@permission_required("authorization_reject")
def reject_request(request_id):
    """Rechaza el pedido completo con su motivo."""

    user_id = session.get("user_id")
    if user_id is None:
        logger.info("401 al rechazar el pedido %s: usuario no autenticado", request_id)

        flash("Debés iniciar sesión para rechazar pedidos.", "warning")
        return redirect(url_for("auth.login_form"))

    payload = {
        "ultima_modificacion": request.form.get("ultima_modificacion"),
        "motivo": request.form.get("motivo"),
    }

    try:
        AuthorizationService.reject_request(request_id, user_id, payload)
    except AppError as error:
        _flash_error(error)
        return redirect(url_for("authorizations.get_authorization_detail", request_id=request_id))

    flash("Pedido rechazado correctamente.", "success")
    return redirect(url_for("authorizations.get_authorization_detail", request_id=request_id))