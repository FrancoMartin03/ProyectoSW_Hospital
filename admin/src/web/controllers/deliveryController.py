from flask import Blueprint, render_template, request, redirect, url_for, flash, session, jsonify
from dataclasses import asdict
from datetime import date
from src.core.services.deliveryService import (
    DeliveryService,
    InvalidMealTypeError,
    InvalidResponsibleDNIError,
    MealAlreadyDeliveredError,
    MealNotAuthorizedError,
)
from src.core.DTOs.delivery_dto import RegistrarEntregasDTO, PersonaEntregaDTO
from src.core.enums.tipoComida_enum import TipoComida
from src.web.handlers.permisos import permission_required
from src.web.handlers.pagination import parse_page_size

delivery_bp = Blueprint('deliveries', __name__, url_prefix='/api/deliveries')

@delivery_bp.route('/options', methods=['GET'])
@permission_required('gestionar_entregas/pedidos') 
def delivery_options():
    """Muestra las opciones del módulo de pedidos y entregas."""
    if session.get("user_id") is None:
        return redirect(url_for("auth.login_form"))
    return render_template("deliveries/options.html")


@delivery_bp.route('/', methods=['GET'])
@permission_required('listar_entregas')
def list_deliveries():
    """Listar las entregas con filtros y paginación (máximo 25 por pág.)"""
    if session.get("user_id") is None:
        return redirect(url_for("auth.login_form"))

    page = max(request.args.get('page', 1, type=int), 1)
    per_page = parse_page_size(request.args.get("per_page", 25))
    filters = {
        "fecha_desde": request.args.get("fecha_desde", ""),
        "fecha_hasta": request.args.get("fecha_hasta", ""),
        "sector": request.args.get("sector_id", type=int),
        "tipo_comida": request.args.get("tipo_comida", ""),
    }

    try:
        resultado = DeliveryService.get_paginated_deliveries(
            page=page, per_page=per_page, filters=filters
        )
        sectores = DeliveryService.get_delivery_sectors()
        tipos_comida = [tipo.value for tipo in TipoComida]
    except ValueError as error:
        flash(str(error), "danger")
        return redirect(url_for("deliveries.list_deliveries"))

    return render_template(
        "deliveries/list_deliveries.html",
        entregas=resultado["deliveries"],
        pagination=resultado,
        filters=filters,
        sectores=sectores,
        tipos_comida=tipos_comida,
        per_page=per_page,
        query_args={
            "fecha_desde": filters["fecha_desde"],
            "fecha_hasta": filters["fecha_hasta"],
            "sector_id": filters["sector"],
            "tipo_comida": filters["tipo_comida"],
        },
    )


@delivery_bp.route('/register', methods=['GET'])
@permission_required('registrar_entregas')
def register_deliveries_page():
    """Muestra el formulario para registrar entregas."""
    if session.get("user_id") is None:
        return redirect(url_for("auth.login_form"))
    return render_template("deliveries/register_deliveries.html")


@delivery_bp.route('/', methods=['POST'])
@permission_required('registrar_entregas')
def register_delivery():
    """Registrar una entrega (con id de cada persona incluida, tipo_comida, etc.)"""
    """Retorna la entrega registrada con fecha, hora, usuario del sector comedor que la efectuó, etc."""
    """+ info en pág 32 y 33"""

    user_id = session.get("user_id")
    if user_id is None:
        return jsonify({"error":"No autenticado"}), 401

    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "El cuerpo debe ser un objeto JSON válido"}), 400

    personas = data.get("personas")
    if not isinstance(personas, list) or (len(personas) == 0 ):
        return jsonify({"error":"Se debe indicar al menos 1 persona"}), 400
    
    try: 
        lista_personas_dto = [PersonaEntregaDTO(**p) for p in personas]

        registro_dto = RegistrarEntregasDTO(personas=lista_personas_dto)

        DeliveryService.register_deliveries(user_id,registro_dto)

    except TypeError as e:
        return jsonify({"error":"Formato de datos de persona inválido","detalles": str(e)}), 400 #flash(str(error)
    
    except MealNotAuthorizedError as error:
        return jsonify({"error": f"{error.dni} no tiene autorización vigente para esa comida"}), 400

    except MealAlreadyDeliveredError as error:
        return jsonify({"error": f"La comida de {error.dni} ya fue entregada o está duplicada"}), 409

    except InvalidMealTypeError as error:
        return jsonify({"error": f"Tipo de comida o menú inválido para {error.dni}"}), 400

    except InvalidResponsibleDNIError as error:
        return jsonify({"error": f"No existe una persona responsable con DNI {error.dni}"}), 400

    return jsonify({"mensaje":"Entregas registradas existosamente"}),201

@delivery_bp.route('/<int:delivery_id>', methods=['GET'])
@permission_required('listar_entregas')
def get_delivery(delivery_id):
    """Obtiene el detalle de una entrega para los roles autorizados."""
    user_id = session.get("user_id")
    if user_id is None:
        return jsonify({"error": "No autenticado"}), 401

    detalle = DeliveryService.get_delivery_detail(delivery_id)
    if detalle is None:
        return jsonify({"error": "Entrega no encontrada"}), 404

    return jsonify(asdict(detalle)), 200

@delivery_bp.route('/summary',methods=['GET'])
@permission_required('ver_resumen_entregas')
def summary():
    """Muestra el resumen de solicitudes autorizadas y entregas realizadas."""
    user_id = session.get("user_id")
    if user_id is None:
        return jsonify({"error": "No autenticado"}), 401

    fecha_solicitada = request.args.get("fecha")
    filters = {
        "fecha": (
            fecha_solicitada.strip()
            if fecha_solicitada is not None
            else date.today().isoformat()
        ),
        "tipo_comida": request.args.get("tipo_comida", "").strip(),
        "sector": request.args.get("sector", "").strip(),
    }
    error = None
    resumen = []

    try:
        resumen = DeliveryService.get_delivery_summary(filters)
    except ValueError as exception:
        error = str(exception)

    return render_template(
        "deliveries/summary.html",
        resumen=resumen,
        filters=filters,
        sectores=DeliveryService.get_delivery_sectors(),
        tipos_comida=[tipo.value for tipo in TipoComida],
        error=error,
    )
