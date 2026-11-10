from http import HTTPStatus
from flask import Blueprint, jsonify, request, g
from src.core.services.personnelService import PersonnelService
from .decorators import token_required, error_response, permission_required

personnel_api_bp = Blueprint("personnel_api", __name__, url_prefix="/api/personnel")

def person_to_dict(person):
    """Convierte un objeto Persona a diccionario JSON."""
    return {
        "dni": person.dni,
        "nombreCompleto": person.nombreCompleto,
        "tipo_id": person.tipo_id,
        "tipoPersona": person.tipo.TipoPersona if person.tipo else None,
        "tipoMenu_id": person.tipoMenu_id,
        "tipoMenu": person.tipoMenu.nombre if person.tipoMenu else None,
        "sector_id": person.sector_id,
        "sector": person.sector.nombre if person.sector else "Sin sector (Residente)",
        "activo": person.activo,
        "fechaCreacion": person.fechaCreacion.isoformat() if person.fechaCreacion else None
    }

@personnel_api_bp.get("")
@token_required
@permission_required("listar_personal")
def get_personnel():
    """Obtiene el listado paginado de personal con filtros y reglas de rol."""
    try:
        page = int(request.args.get("page", 1))
        per_page = int(request.args.get("per_page", 25))
        
        # Se castea a int sólo si vienen con valor y no están vacíos
        tipo_id_arg = request.args.get("tipo_id")
        sector_id_arg = request.args.get("sector_id")
        tipo_menu_id_arg = request.args.get("tipo_menu_id")

        filters = {
            "dni": request.args.get("dni"),
            "nombre": request.args.get("nombre"),
            "tipo_id": int(tipo_id_arg) if tipo_id_arg and tipo_id_arg != "" else None,
            "sector_id": int(sector_id_arg) if sector_id_arg and sector_id_arg != "" else None,
            "tipo_menu_id": int(tipo_menu_id_arg) if tipo_menu_id_arg and tipo_menu_id_arg != "" else None,
            "activo": request.args.get("activo").lower() == 'true' if request.args.get("activo") else True,
            "sort_by": request.args.get("sort_by", "nombreCompleto"),
            "direction": request.args.get("direction", "asc")
        }

        user_role = g.user.rol.nombre if g.user and g.user.rol else None
        user_sector_id = g.user.sector_id if g.user else None

        result = PersonnelService.get_paginated_personnel(
            page=page,
            per_page=per_page,
            filters=filters,
            user_role=user_role,
            user_sector_id=user_sector_id
        )

        return jsonify({
            "total": result["total"],
            "pages": result["pages"],
            "current_page": result["current_page"],
            "personnel": [person_to_dict(p) for p in result["personnel"]]
        }), HTTPStatus.OK

    except Exception as e:
        return error_response(str(e), HTTPStatus.BAD_REQUEST)

@personnel_api_bp.post("/crear-personal")
@token_required
@permission_required("crear_personal")
def create_person():
    """Crea un nuevo registro de personal."""
    data = request.get_json(silent=True) or {}
    try:
        user_role = g.user.rol.nombre if g.user and g.user.rol else None
        user_sector_id = g.user.sector_id if g.user else None

        new_person = PersonnelService.create_person(
            data, 
            user_role=user_role, 
            user_sector_id=user_sector_id
        )
        return jsonify(person_to_dict(new_person)), HTTPStatus.CREATED
    except ValueError as e:
        return error_response(str(e), HTTPStatus.BAD_REQUEST)

@personnel_api_bp.put("/<dni>")
@token_required
@permission_required("editar_personal")
def update_person(dni):
    """Actualiza los datos de una persona."""
    data = request.get_json(silent=True) or {}
    try:
        user_role = g.user.rol.nombre if g.user and g.user.rol else None
        user_sector_id = g.user.sector_id if g.user else None

        updated_person = PersonnelService.update_person(
            dni, 
            data, 
            user_role=user_role, 
            user_sector_id=user_sector_id
        )
        return jsonify(person_to_dict(updated_person)), HTTPStatus.OK
    except ValueError as e:
        return error_response(str(e), HTTPStatus.BAD_REQUEST)

@personnel_api_bp.delete("/<dni>")
@token_required
@permission_required("eliminar_personal")
def delete_person(dni):
    """Realiza baja lógica o física según corresponda."""
    try:
        user_role = g.user.rol.nombre if g.user and g.user.rol else None
        user_sector_id = g.user.sector_id if g.user else None

        resultado = PersonnelService.delete_or_deactivate_person(
            dni, 
            user_role=user_role, 
            user_sector_id=user_sector_id
        )
        return jsonify(resultado), HTTPStatus.OK
    except ValueError as e:
        return error_response(str(e), HTTPStatus.BAD_REQUEST)

@personnel_api_bp.get("/metadata")
@token_required
@permission_required("listar_personal")
def get_metadata():
    """Devuelve tipos de personal, menús y sectores disponibles a través del servicio."""
    try:
        tipos_personal = PersonnelService.get_all_personnel_types()
        tipos_menu = PersonnelService.get_all_menu_types()
        sectores = PersonnelService.get_all_sectors()  
        
        return jsonify({
            "tipos_personal": [{"id": t.tipo_persona_id, "nombre": t.TipoPersona} for t in tipos_personal],
            "tipos_menu": [{"id": m.tipo_menu_id, "nombre": m.nombre} for m in tipos_menu],
            "sectores": [{"id": s.sector_id, "nombre": s.nombre} for s in sectores]
        }), HTTPStatus.OK
    except Exception as e:
        return error_response(str(e), HTTPStatus.BAD_REQUEST)

@personnel_api_bp.post("/import-preview")
@token_required
@permission_required("importar_personal")
def import_preview():
    """Recibe el archivo CSV, lo analiza y retorna un JSON con la previsualización (nuevos, existentes, errores)."""
    if 'archivo_csv' not in request.files:
        return error_response("No se ha proporcionado ningún archivo.", HTTPStatus.BAD_REQUEST)
    
    file = request.files['archivo_csv']
    if file.filename == '':
        return error_response("Archivo seleccionado inválido.", HTTPStatus.BAD_REQUEST)

    try:
        analisis = PersonnelService.preview_csv_import(file)
        return jsonify(analisis), HTTPStatus.OK
    except ValueError as e:
        return error_response(str(e), HTTPStatus.BAD_REQUEST)
    except Exception as e:
        return error_response("Error interno al procesar el archivo CSV.", HTTPStatus.INTERNAL_SERVER_ERROR)

@personnel_api_bp.post("/import-confirm")
@token_required
@permission_required("importar_personal")
def import_confirm():
    """Recibe los registros seleccionados vía JSON y efectúa la importación masiva."""
    data = request.get_json(silent=True) or {}
    seleccionados = data.get('registros_seleccionados', [])
    
    if not seleccionados:
        return error_response("No se seleccionó ningún registro para importar.", HTTPStatus.BAD_REQUEST)

    try:
        user_role = g.user.rol.nombre if g.user and g.user.rol else None
        user_sector_id = g.user.sector_id if g.user else None

        importados = PersonnelService.process_confirm_import(
            seleccionados, 
            user_role=user_role, 
            user_sector_id=user_sector_id
        )
        
        return jsonify({
            "message": f"¡Importación exitosa! Se registraron {importados} personas correctamente.",
            "importados": importados
        }), HTTPStatus.OK
    except Exception as e:
        return error_response(str(e), HTTPStatus.BAD_REQUEST)