from flask import Blueprint, render_template, request, redirect, url_for, flash, session, jsonify
from core.services.deliveryService import DeliveryService
from core.services.userService import UserService


delivery_bp = Blueprint('deliveries', __name__, url_prefix='/api/deliveries')

@delivery_bp.route('/', methods=['GET'])
def list_deliveries():
    """Listar las entregas con filtros y paginación (máximo 25 por pág.)"""

@delivery_bp.route('/', methods=['POST'])
def register_delivery():
    """Registrar una entrega (con id de cada persona incluida, tipo_comida, etc.)"""
    """Retorna la entrega registrada con fecha, hora, usuario del sector comedor que la efectuó, etc."""
    """+ info en pág 32 y 33"""

    user_id = session["user_id"]
    if user_id is None:
        return jsonify({"error":"No autenticado"}), 401

    usuario = UserService.get_user_by_id(user_id)

    if usuario is None:
        return jsonify({"error": "Usuario no válido"}), 401

    if usuario.rol.nombre != "Sector Comedor":
        return jsonify({"error": "No posee el rol requerido"}), 403

    data = request.json
    if not isinstance(data,dict):
        return jsonify({"error":"El cuerpo debe ser un JSON válido"}), 400

    personas = data.get["personas"]
    if not isinstance(personas, list) or (len(personas) == 0 ):
        return jsonify({"error":"Se debe indicar al menos 1 persona"}), 400

    
    
    try:
        for persona_dni in personas:
            tipoComida = data.get["tipoComida"]
            tipoMenu = data.get["tipo"]
            autorizacion = DeliveryService.validate_meal(persona_dni,tipoComida,tipoMenu)
            if autorizacion
            new_delivery = DeliveryService.register_delivery(autorizacion)
        
        return jsonify(new_delivery), 201
    except ValueError as e:


@delivery_bp.route('/<int:delivery_id>', methods=['GET'])
def get_delivery(delivery_id):
    """Obtiene el detalle completo de una entrega"""

@delivery_bp.route('/summary',methods=['GET'])
def summary():
    """Obtiene el resumen de entregas, de una fecha o tipo_comida"""
    """totales autorizados vs entregados, filtrados por tipo_comida y tipo_menu"""