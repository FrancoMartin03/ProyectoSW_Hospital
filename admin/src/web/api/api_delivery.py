from dataclasses import asdict
from datetime import date
from http import HTTPStatus

from flask import Blueprint, g, jsonify, request

from src.core.DTOs.delivery_dto import (PersonaEntregaDTO,RegistrarEntregasDTO,ResponsableEntregaDTO)
from src.core.enums.solicitud_enum import EstadoSolicitud
from src.core.enums.tipoComida_enum import TipoComida
from src.core.services.deliveryService import (
    DeliveryService,
    AmbiguousAuthorizedMealError,
    InvalidMealTypeError,
    InvalidPersonDNIError,
    InvalidResponsibleError,
    MealAlreadyDeliveredError,
    MealNotAuthorizedError,
)
from src.web.handlers.pagination import parse_page_size
from .decorators import permission_required, token_required


delivery_api_bp = Blueprint("deliveries_api", __name__, url_prefix="/api/delivery")


@delivery_api_bp.route("/list", methods=["GET"], strict_slashes=False)
@token_required
@permission_required("delivery_index")
def list_deliveries():
    """Devuelve las entregas aplicando filtros y paginación."""
    page = max(request.args.get("page", 1, type=int), 1)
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
    except ValueError as error:
        return jsonify({"error": str(error)}), HTTPStatus.BAD_REQUEST

    return jsonify({
        "total": resultado["total"],
        "pages": resultado["pages"],
        "current_page": resultado["current_page"],
        "per_page": per_page,
        "deliveries": [asdict(delivery) for delivery in resultado["deliveries"]],
        "filters": filters,
        "sectores": [
            {"sector_id": sector.sector_id, "nombre": sector.nombre}
            for sector in sectores
        ],
        "tipos_comida": [tipo.value for tipo in TipoComida],
    }), HTTPStatus.OK


@delivery_api_bp.route("/registration/add", methods=["POST"])
@token_required
@permission_required("delivery_register_add")
def add_delivery_to_registration():
    """Recibe un DNI y un tipo de comida; verifica que la persona tenga autorización vigente
       y que la comida no haya sido entregada. No registra la entrega: agrega la solicitud de la persona
       al listado de solicitudes a entregar"""
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "El cuerpo debe ser un objeto JSON válido."}), HTTPStatus.BAD_REQUEST

    raw_dni = data.get("dni", "")
    raw_tipo_comida = data.get("tipo_comida", "")
    if not isinstance(raw_dni, str) or not isinstance(raw_tipo_comida, str):
        return jsonify({
            "error": "El DNI y el tipo de comida deben ser cadenas de texto."
        }), HTTPStatus.BAD_REQUEST

    dni = raw_dni.strip()
    try:
        try:
            tipo_comida = TipoComida(raw_tipo_comida.strip())
        except ValueError:
            raise InvalidMealTypeError(dni)

        if not dni.isascii() or not dni.isdigit() or not 7 <= len(dni) <= 8:
            raise InvalidPersonDNIError(dni)

        solicitud = DeliveryService.validate_meal(dni, tipo_comida)
        if solicitud is None:
            raise MealNotAuthorizedError(dni)
        if solicitud.estado == EstadoSolicitud.ENTREGADA:
            raise MealAlreadyDeliveredError(dni, tipo_comida)

    except MealNotAuthorizedError as error:
        return jsonify({"error": f"El DNI {error.dni} no posee autorización vigente para esa comida."}), HTTPStatus.UNPROCESSABLE_ENTITY

    except MealAlreadyDeliveredError as error:
        return jsonify({"error": (f"La comida {error.tipo_comida.value} de la persona con DNI {error.dni} ""ya fue entregada o está duplicada.")}), HTTPStatus.CONFLICT

    except (InvalidPersonDNIError, InvalidMealTypeError) as error:
        if isinstance(error, InvalidPersonDNIError):
            message = f"El DNI de la persona {error.dni} no es válido."
        else:
            message = f"Tipo de comida inválido para {error.dni}."
        return jsonify({"error": message}), HTTPStatus.BAD_REQUEST

    except AmbiguousAuthorizedMealError as error:
        return jsonify({"error": str(error)}), HTTPStatus.BAD_REQUEST

    return jsonify({
        "person_id": dni,
        "tipo_comida": tipo_comida.value,
        "tipo_menu": solicitud.tipoMenu.tipo.value,
    }), HTTPStatus.OK


@delivery_api_bp.route("/", methods=["POST"], strict_slashes=False)
@token_required
@permission_required("delivery_register")
def register_delivery():
    """Registra una o más entregas recibidas en el cuerpo JSON."""
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "El cuerpo debe ser un objeto JSON válido."}), HTTPStatus.BAD_REQUEST

    personas = data.get("personas")
    if not isinstance(personas, list) or not personas:
        return jsonify({"error": "Se debe indicar al menos una persona."}), HTTPStatus.BAD_REQUEST

    try:
        if not all(isinstance(persona, dict) for persona in personas):
            raise TypeError("Cada persona debe ser un objeto JSON.")

        personas_dto = [
            PersonaEntregaDTO(
                person_id=persona.get("person_id", persona.get("dni")),
                tipo_comida=persona.get(
                    "tipo_comida", persona.get("tipoComida")
                ),
            )
            for persona in personas
        ]

        included_people = {
            persona.person_id
            for persona in personas_dto
            if isinstance(persona.person_id, str)
        }

        responsable = None
        if len(included_people) > 1:
            raw_responsable = data.get("responsable")
            if raw_responsable is not None:
                if not isinstance(raw_responsable, dict):
                    raise TypeError("El responsable debe ser un objeto JSON.")
                responsable = ResponsableEntregaDTO(**raw_responsable)

        registro_dto = RegistrarEntregasDTO(personas=personas_dto,responsable=responsable)
        entregas = DeliveryService.register_deliveries(g.user.user_id, registro_dto)
    except TypeError as error:
        return jsonify({
            "error": "Formato de datos de persona inválido.",
            "details": str(error),
        }), HTTPStatus.BAD_REQUEST
    except MealNotAuthorizedError as error:
        return jsonify({
            "error": f"El DNI {error.dni} no posee autorización vigente para esa comida."
        }), HTTPStatus.UNPROCESSABLE_ENTITY
    except MealAlreadyDeliveredError as error:
        return jsonify({
            "error": (f"La comida {error.tipo_comida.value} de la persona con DNI {error.dni} ""ya fue entregada o está duplicada.")}), HTTPStatus.CONFLICT
    except InvalidMealTypeError as error:
        return jsonify({
            "error": f"Tipo de comida inválido para {error.dni}."
        }), HTTPStatus.BAD_REQUEST
    except InvalidPersonDNIError as error:
        return jsonify({"error": f"El DNI de la persona {error.dni} no es válido."}), HTTPStatus.BAD_REQUEST
    except (InvalidResponsibleError, AmbiguousAuthorizedMealError) as error:
        return jsonify({"error": str(error)}), HTTPStatus.BAD_REQUEST

    return jsonify({
        "message": "Entregas registradas exitosamente.",
        "status": HTTPStatus.CREATED.value,
        "deliveries": [
            {
                "entrega_id": entrega.entrega_id,
                "autorizacion_id": entrega.autorizacion_id,
                "solicitud_id": entrega.solicitud_id,
                "persona_dni": entrega.persona_dni,
                "responsable_dni": entrega.responsable_dni,
                "responsable_nombre": entrega.responsable_nombre,
                "responsable_apellido": entrega.responsable_apellido,
                "fecha_hora_entrega": entrega.fechahora.isoformat(),
            }
            for entrega in entregas
        ],
    }), HTTPStatus.CREATED


@delivery_api_bp.route("/detail/<int:delivery_id>", methods=["GET"])
@token_required
@permission_required("delivery_index_detail")
def get_delivery(delivery_id):
    """Devuelve el detalle de una entrega."""
    detalle = DeliveryService.get_delivery_detail(delivery_id)
    if detalle is None:
        return jsonify({"error": "Entrega no encontrada."}), HTTPStatus.NOT_FOUND

    return jsonify(asdict(detalle)), HTTPStatus.OK


@delivery_api_bp.route("/summary/data", methods=["GET"])
@token_required
@permission_required("delivery_summary")
def summary():
    """Devuelve el resumen de solicitudes autorizadas y entregas realizadas."""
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

    try:
        resumen = DeliveryService.get_delivery_summary(filters)
        sectores = DeliveryService.get_delivery_sectors()
    except ValueError as error:
        return jsonify({"error": str(error)}), HTTPStatus.BAD_REQUEST

    return jsonify({
        "summary": resumen,
        "filters": filters,
        "sectores": [
            {"sector_id": sector.sector_id, "nombre": sector.nombre}
            for sector in sectores
        ],
        "tipos_comida": [tipo.value for tipo in TipoComida],
    }), HTTPStatus.OK
