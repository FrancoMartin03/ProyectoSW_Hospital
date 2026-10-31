from dataclasses import asdict

from flask import (
    Blueprint,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from src.core.services.authorizationService import AuthorizationService
from src.core.services.sectorService import SectorService
from src.web.handlers.permisos import permission_required
from src.web.handlers.pagination import parse_page_size


authorizations_bp = Blueprint("authorizations", __name__, url_prefix="/api/v1/authorizations")


@authorizations_bp.route("/", methods=["GET"])
@permission_required("authorization_index")
def list_authorizations():
    """Lista los pedidos y acepta filtros por query string."""
    page = request.args.get("page", 1, type=int)
    per_page = parse_page_size(request.args.get("per_page", 25))
    filters = {
        "fecha_desde": request.args.get("fecha_desde", ""),
        "fecha_hasta": request.args.get("fecha_hasta", ""),
        "sector": request.args.get("sector", ""),
        "estado": request.args.get("estado", ""),
    }

    try:
        sectores = SectorService.get_sectors()["sectores"]
        resultado = AuthorizationService.get_paginated_requests(
            page=page, per_page=per_page, filters=filters
        )
    except ValueError as exc:
        error_payload = {"error": "No se pudieron obtener los pedidos: " + str(exc), "status": 400}
        print(f"[API CONSOLE LOG] 400 Bad Request: {error_payload}")

        flash("No se pudieron obtener los pedidos: " + str(exc), "danger")
        return redirect(url_for("authorizations.list_authorizations"))

    return render_template(
        "authorizations/authorization.html",
        pedidos=resultado["authorizations"],
        pagination=resultado["pagination"],
        filters=filters,
        sectores=sectores,
        per_page=per_page,
        query_args=filters,
    )


@authorizations_bp.route("/<int:request_id>", methods=["GET"])
@permission_required("authorization_show")
def get_authorization_detail(request_id):
    filters = {
        "tipo_comida": request.args.get("tipo_comida", ""),
        "tipo_menu": request.args.get("tipo_menu", ""),
    }
    try:
        detalle = AuthorizationService.get_request_detail(request_id, filters=filters)
    except ValueError as exc:
        error_payload = {"error": "No se pudo obtener el detalle del pedido: " + str(exc), "status": 404}
        print(f"[API CONSOLE LOG] 404 Not Found: {error_payload}")

        flash("No se pudo obtener el detalle del pedido: " + str(exc), "warning")
        return redirect(url_for("authorizations.list_authorizations"))
    

    return render_template(
        "authorizations/detail.html",
        detalle=detalle,
        filters=filters,
    )


@authorizations_bp.route("/<int:request_id>", methods=["POST"])
@permission_required("authorization_update")
def authorize_request(request_id):

    user_id = session.get("user_id")
    
    if user_id is None:
        error_payload = {"error": "Usuario no autenticado.", "status": 401}
        print(f"[API CONSOLE LOG] 401 Unauthorized: {error_payload}")
        return redirect((url_for("auth.login_form")))

    detalle = AuthorizationService.get_request_detail(request_id)

    # el checkbox del frontend manda solo las seleccionadas, necesito el detalle para conocer todas las solicitudes
    ids_autorizadas = {
        int(solicitud_id) # esto es para convertir los ids de string a int
        for solicitud_id in request.form.getlist("autorizadas") # request recupera los ids, y lo parseo a int para compararlo con el detalle
    }

    decisions = [
        {
            "solicitud_id": solicitud.solicitud_id,
            "autorizada": solicitud.solicitud_id in ids_autorizadas # esto es para marcar como autorizadas las que están en el set de ids_autorizadas
        }
        for solicitud in detalle.solicitudes
    ]

    try:
        pedidoActualizadoDTO = AuthorizationService.authorize_request(request_id, user_id, decisions)
    except ValueError as exc:
        error_payload = {"error": "No se pudo autorizar el pedido: " + str(exc), "status": 400}
        print(f"[API CONSOLE LOG] 400 Bad Request: {error_payload}")

        flash("No se pudo autorizar el pedido: " + str(exc), "warning")
        return redirect(url_for("authorizations.list_authorizations"))

    if pedidoActualizadoDTO.resultado == "Autorizado":
        success_payload = {"message": "Pedido autorizado correctamente.", "status": 200, "pedido": asdict(pedidoActualizadoDTO) if hasattr(pedidoActualizadoDTO, '__dataclass_fields__') else str(pedidoActualizadoDTO)}
        print(f"[API CONSOLE LOG] 200 OK: {success_payload}")

        flash("Pedido autorizado correctamente.", "success")
    else:
        success_payload = {"message": "Pedido rechazado correctamente.", "status": 200, "pedido": str(pedidoActualizadoDTO)}
        print(f"[API CONSOLE LOG] 200 OK: {success_payload}")

        flash("Pedido rechazado correctamente.", "success")
   
    return redirect(url_for("authorizations.list_authorizations"))


@authorizations_bp.route("/<int:request_id>/reject", methods=["POST"])
@permission_required("authorization_reject")
def reject_request(request_id):

    user_id = session.get("user_id")
    if user_id is None:
        error_payload = {"error": "Debés iniciar sesión para rechazar pedidos.", "status": 401}
        print(f"[API CONSOLE LOG] 401 Unauthorized: {error_payload}")

        flash("Debés iniciar sesión para rechazar pedidos.", "warning")
        return redirect(url_for("auth.login_form"))

    try:
        resultado = AuthorizationService.reject_request(request_id, user_id)
    except ValueError as exc:
        error_payload = {"error": "No se pudo rechazar el pedido: " + str(exc), "status": 400}
        print(f"[API CONSOLE LOG] 400 Bad Request: {error_payload}")

        flash("No se pudo rechazar el pedido: " + str(exc), "warning")
        return redirect(url_for("authorizations.list_authorizations"))

    success_payload = {"message": "Pedido rechazado correctamente.", "status": 200, "resultado": str(resultado)}
    print(f"[API CONSOLE LOG] 200 OK: {success_payload}")

    flash("Pedido rechazado correctamente.", "success")
    return redirect(url_for("authorizations.list_authorizations"))