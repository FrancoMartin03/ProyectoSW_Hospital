from http import HTTPStatus
from flask import Blueprint, jsonify, request, g
from sqlalchemy import select, func

from src.core.database import db
from src.core.services.sectorService import SectorService
from src.core.services.summaryService import validar_filtro_select
from src.core.DTOs.sector_dto import SectorUpdateDTO, SectorCreateDTO
from src.core.excepciones.excepciones import ValidationError, ConflictError, NotFoundError
from src.web.handlers.pagination import parse_page_size
from .decorators import token_required, error_response, permission_required

sector_api_bp = Blueprint('sector_api', __name__, url_prefix='/api/sectors')

def sector_dto_to_dict(dto):
    """Convierte un SectorEntregaDTO o SectorResponseDTO a diccionario JSON."""
    if not dto:
        return None

    # Detecta si es SectorResponseDTO (usa 'id') o SectorEntregaDTO (usa 'sector_id')
    sector_id = getattr(dto, "sector_id", getattr(dto, "id", None))
    fecha_creacion = getattr(dto, "fechacreacion", getattr(dto, "fechaCreacion", None))
    
    # Formatear la fecha si viene como string ISO o datetime
    if isinstance(fecha_creacion, str):
        fecha_str = fecha_creacion
    elif fecha_creacion:
        fecha_str = fecha_creacion.isoformat()
    else:
        fecha_str = None

    jefes_list = getattr(dto, "jefes", []) or []

    return {
        "sector_id": sector_id,
        "nombre": dto.nomb,
        "descripcion": dto.desc,
        "activo": dto.activo,
        "es_residentes": getattr(dto, "es_residentes", False),  # ✅ AGREGADO AQUI
        "fechaCreacion": fecha_str,
        "jefes": [
            {
                "user_id": j.user_id,
                "nombre_completo": j.nombreCompleto
            }
            for j in jefes_list if hasattr(j, "user_id")
        ]
    }

def persona_dto_to_dict(dto):
    """Convierte un PersonaDTO a diccionario JSON."""
    if not dto:
        return None

    return {
        "dni": dto.dni,
        "nombreCompleto": dto.nombreCompleto,
        "tipo": dto.tipo,
        "sector_id": dto.sector_id,
        "activo": dto.activo
    }

@sector_api_bp.post("")
@token_required
@permission_required("sector_new")
def create():
    """Crea un nuevo sector en el sistema."""
    data = request.get_json(silent=True) or {}
    jefes_ids = data.get("jefes_ids", [])

    try:
        # Construcción del DTO a partir de los datos JSON recibidos
        create_dto = SectorCreateDTO.from_dict(data, jefes_ids=jefes_ids)
        new_sector_dto = SectorService.create_sector(create_dto)

        return jsonify({
            "message": f"Sector '{new_sector_dto.nomb}' creado exitosamente.",
            "sector": sector_dto_to_dict(new_sector_dto)
        }), HTTPStatus.CREATED

    except ValidationError as e:
        return error_response(str(e), HTTPStatus.BAD_REQUEST)
    except ConflictError as e:
        return error_response(str(e), HTTPStatus.CONFLICT)
    except ValueError as e:
        return error_response(str(e), HTTPStatus.BAD_REQUEST)
    except Exception as e:
        return error_response(str(e), HTTPStatus.INTERNAL_SERVER_ERROR)

@sector_api_bp.put("/<int:sector_id>")
@token_required
@permission_required("sector_update")
def update(sector_id):
    """Actualiza la información de un sector existente y sus jefes asignados."""
    data = request.get_json(silent=True) or {}
    jefes_ids = data.get("jefes_ids", [])

    try:
        update_dto = SectorUpdateDTO.from_dict(sector_id, data, jefes_ids=jefes_ids)
        updated_sector_dto = SectorService.update_sector(update_dto)

        if not updated_sector_dto:
            return error_response("Sector no encontrado.", HTTPStatus.NOT_FOUND)

        return jsonify({
            "message": f"Sector '{updated_sector_dto.nomb}' modificado correctamente.",
            "sector": sector_dto_to_dict(updated_sector_dto)
        }), HTTPStatus.OK

    except ValidationError as e:
        return error_response(str(e), HTTPStatus.BAD_REQUEST)
    except ConflictError as e:
        return error_response(str(e), HTTPStatus.CONFLICT)
    except ValueError as e: 
        return error_response(str(e), HTTPStatus.BAD_REQUEST)
    except Exception as e:
        return error_response(str(e), HTTPStatus.INTERNAL_SERVER_ERROR)

@sector_api_bp.get("")
@token_required
@permission_required("sector_index")
def index():
    """Obtiene el listado paginado de sectores filtrado por estado, nombre y jefe."""
    try:
        estado = validar_filtro_select(valor=request.args.get("estado"),opciones=["activo", "inactivo", "todos"],nombre_campo="estado",default="activo")
        order_by = validar_filtro_select(valor=request.args.get("order_by"),opciones=["nombre", "fechacreacion", "sector_id"],nombre_campo="campo de ordenamiento",default="sector_id")
        order_dir = validar_filtro_select(valor=request.args.get("order_dir"),opciones=["asc", "desc"],nombre_campo="dirección de ordenamiento",default="asc")

        jefe_id = None
        jefe_id_ver = request.args.get("jefe_id", "").strip()
        if jefe_id_ver:
            if not jefe_id_ver.isdigit():
                raise ValidationError("El identificador del jefe debe ser numérico.")
            jefe_id = int(jefe_id_ver)
        if estado == "todos":
            estado_bool = None
        elif estado == "inactivo":
            estado_bool = False
        else:
            estado_bool = True

        nombre = request.args.get("nombre", "").strip()
        page = max(request.args.get("page", 1, type=int), 1)
        per_page = parse_page_size(request.args.get("per_page", 25))

        filters = {
            "estado": estado_bool,
            "nombre": nombre if nombre else None,
            "jefe_id": jefe_id if jefe_id else None
        }

        result = SectorService.get_sectors(
            page=page, 
            per_page=per_page, 
            filters=filters, 
            order_by=order_by, 
            order_dir=order_dir
        )

        # Consulta auxiliar de jefes disponibles para los select de filtro en el frontend
        todos_los_jefes = SectorService.get_jefes_de_servicio()

        return jsonify({
            "total": result["total"],
            "pages": result["pages"],
            "current_page": result["current_page"],
            "per_page": per_page,
            "sectores": [sector_dto_to_dict(s) for s in result["sectores"]],
            "jefes_filtro": [
                {"user_id": j.user_id, "nombre_completo": j.nombreCompleto}
                for j in todos_los_jefes
            ]
        }), HTTPStatus.OK

    except ValidationError as e:
        return error_response(str(e), HTTPStatus.BAD_REQUEST)
    except Exception as e:
        return error_response(str(e), HTTPStatus.INTERNAL_SERVER_ERROR)

@sector_api_bp.get("/<int:sector_id>")
@token_required
@permission_required("sector_show")
def get_sector(sector_id):
    """Devuelve los detalles de un sector específico."""
    user_role = g.user.rol.nombre if g.user and g.user.rol else None
    user_sector_id = getattr(g.user, "sector_id", None)

    if user_role == "Jefe de Servicio" and user_sector_id != sector_id:
        return error_response("Usted no es jefe de servicio de este sector.", HTTPStatus.FORBIDDEN)

    try:
        sector_dto = SectorService.get_sector_by_id(sector_id)
        
        jefes_candidatos = SectorService.get_jefes_para_edicion(sector_id)
        jefes_actuales_ids = [j.user_id for j in sector_dto.jefes]

        return jsonify({
            "sector": sector_dto_to_dict(sector_dto),
            "jefes_disponibles": [
                {"user_id": j.user_id, "nombre_completo": j.nombreCompleto}
                for j in jefes_candidatos
            ],
            "selected_jefes": jefes_actuales_ids
        }), HTTPStatus.OK

    except NotFoundError as e:
        return error_response(str(e), HTTPStatus.NOT_FOUND)
    except Exception as e:
        return error_response(str(e), HTTPStatus.INTERNAL_SERVER_ERROR)

@sector_api_bp.get("/<int:sector_id>/personnel")
@token_required
@permission_required("sector_personnel")
def get_sector_personnel(sector_id):
    """Devuelve el personal asignado a un sector específico."""
    user_role = g.user.rol.nombre if g.user and g.user.rol else None
    user_sector_id = getattr(g.user, "sector_id", None)

    if user_role == "Jefe de Servicio" and user_sector_id != sector_id:
        return error_response("Usted no es jefe de servicio de este sector.", HTTPStatus.FORBIDDEN)

    try:
        # Se verifica la existencia previa del sector
        SectorService.get_sector_by_id(sector_id)
        
        page = max(request.args.get("page", 1, type=int), 1)
        per_page = parse_page_size(request.args.get("per_page", 25))
        
        filters = {"sector": sector_id}
        result = SectorService.get_sector_personnel(page=page, per_page=per_page, filters=filters)

        return jsonify({
            "sector_id": sector_id,
            "total": result["total"],
            "pages": result["pages"],
            "current_page": result["current_page"],
            "personal": [persona_dto_to_dict(p) for p in result["personas"]]
        }), HTTPStatus.OK

    except NotFoundError as e:
        return error_response(str(e), HTTPStatus.NOT_FOUND)
    except Exception as e:
        return error_response(str(e), HTTPStatus.INTERNAL_SERVER_ERROR)

@sector_api_bp.delete("/<int:sector_id>")
@token_required
@permission_required("sector_destroy")
def delete(sector_id):
    """Elimina o desactiva un sector según si posee registros históricos o dependencias activas."""
    try:
        resultado = SectorService.delete_sector(sector_id)
        return jsonify({
            "message": "Operación realizada con éxito.",
            "resultado": resultado
        }), HTTPStatus.OK

    except NotFoundError as e:
        return error_response(str(e), HTTPStatus.NOT_FOUND)
    except ConflictError as e:
        return error_response(str(e), HTTPStatus.CONFLICT)
    except Exception as e:
        return error_response(str(e), HTTPStatus.INTERNAL_SERVER_ERROR)