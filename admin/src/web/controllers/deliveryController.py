from flask import Blueprint, render_template, request, redirect, url_for, flash, session, jsonify
from src.core.services.deliveryService import (DeliveryService, MealAlreadyDeliveredError, MealNotAuthorizedError,InvalidMealTypeError)
from src.core.DTOs.delivery_dto import RegistrarEntregasDTO, PersonaEntregaDTO

delivery_bp = Blueprint('deliveries', __name__, url_prefix='/api/deliveries')

@delivery_bp.route('/options', methods=['GET'])
def delivery_options():
    """Muestra las opciones del módulo de pedidos y entregas."""
    if session.get("user_id") is None:
        return redirect(url_for("auth.login_form"))
    return render_template("deliveries/options.html")


@delivery_bp.route('/', methods=['GET'])
def list_deliveries():
    """Listar las entregas con filtros y paginación (máximo 25 por pág.)"""
    if session.get("user_id") is None:
        return redirect(url_for("auth.login_form"))

    page = max(request.args.get('page', 1, type=int), 1)
    per_page = 25
    filters = {
        "fecha_desde": request.args.get("fecha_desde", ""),
        "fecha_hasta": request.args.get("fecha_hasta", ""),
        "sector": request.args.get("sector_id", type=int),
    }

    try:
        resultado = DeliveryService.get_paginated_deliveries(
            page=page, per_page=per_page, filters=filters
        )
        sectores = DeliveryService.get_delivery_sectors()
    except ValueError as error:
        flash(str(error), "danger")
        return redirect(url_for("deliveries.list_deliveries"))

    return render_template(
        "deliveries/list_deliveries.html",
        entregas=resultado["deliveries"],
        pagination=resultado,
        filters=filters,
        sectores=sectores,
    )


@delivery_bp.route('/register', methods=['GET'])
def register_deliveries_page():
    """Muestra el formulario para registrar entregas."""
    if session.get("user_id") is None:
        return redirect(url_for("auth.login_form"))
    return render_template("deliveries/register_deliveries.html")


@delivery_bp.route('/', methods=['POST'])
def register_delivery():
    """Registrar una entrega (con id de cada persona incluida, tipo_comida, etc.)"""
    """Retorna la entrega registrada con fecha, hora, usuario del sector comedor que la efectuó, etc."""
    """+ info en pág 32 y 33"""

    user_id = session.get("user_id")
    if user_id is None:
        return jsonify({"error":"No autenticado"}), 401

    data = request.json

    personas = data.get("personas")
    if not isinstance(personas, list) or (len(personas) == 0 ):
        return jsonify({"error":"Se debe indicar al menos 1 persona"}), 400
    
    try: 
        lista_personas_dto = [PersonaEntregaDTO(**p) for p in personas]

        registro_dto = RegistrarEntregasDTO(personas=lista_personas_dto)

        DeliveryService.register_deliveries(user_id,registro_dto)

    except TypeError as e:
        return jsonify({"error":"Formato de datos de persona inválido","detalles": str(e)}), 400
    
    except MealNotAuthorizedError as error:
        return jsonify({"error": f"{error.dni} no tiene autorización vigente para esa comida"}), 400

    except MealAlreadyDeliveredError as error:
        return jsonify({"error": f"La comida de {error.dni} ya fue entregada o está duplicada"}), 409

    except InvalidMealTypeError as error:
        return jsonify({"error": f"Tipo de comida o menú inválido para {error.dni}"}), 400

    return jsonify({"mensaje":"Entregas registradas existosamente"}),201

@delivery_bp.route('/<int:delivery_id>', methods=['GET'])
def get_delivery(delivery_id):
    """Obtiene el detalle completo de una entrega"""

@delivery_bp.route('/summary',methods=['GET'])
def summary():
    """Obtiene el resumen de entregas, de una fecha o tipo_comida"""
    """totales autorizados vs entregados, filtrados por tipo_comida y tipo_menu"""
