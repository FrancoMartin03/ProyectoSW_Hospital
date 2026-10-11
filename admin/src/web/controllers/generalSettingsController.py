from core.services import generalSettingsService
from src.web.handlers.permisos import permission_required
from flask import Blueprint, jsonify, render_template, request, session

# en el doc de la consigna en realidad los endpoints son:
# GET /api/sectors ; GET /api/sectors/{sector_id} ; GET /api/menu-types y GET /api/personnel-types
# Los dos primeros podrían ir directamente a lo que hizo Cris
generalSettings_bp = Blueprint("generalSettings", __name__, url_prefix="/api/v1/") 

#(Jefe de Servicio, Servicio de Alimentación, Sector Comedor);
# se usa para poblar los combos de selección de menú y funcionalidades que lo requieran . 
@generalSettings_bp.route("/menu-types", methods=["GET"])
@permission_required("ver_configuracion_general")
def get_menu_types():
    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 25, type=int)

    try:
        resultado = generalSettingsService.get_paginated_menu_types(page=page, per_page=per_page)
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    
    return render_template(
        "generalSettings/menu_types.html", # retorna el template de menu_types.html
        menu_types=resultado["menu_types"], # retorna el listado de tipos de menú
        pagination=resultado["pagination"], # retorna la información de paginacion 
    )


#Rol(es): cualquier usuario autenticado de las tres interfaces operativas.
# (Jefe de Servicio, Servicio de Alimentación, Sector Comedor);
#Salida: listado completo de tipos de personal predefinidos
@generalSettings_bp.route("/personnel-types", methods=["GET"])
@permission_required("ver_configuracion_general")
def get_personnel_types():
    page = request.args.get("page", 1, type=int)        
    per_page = request.args.get("per_page", 25, type=int)

    try:
        resultado = generalSettingsService.get_paginated_personnel_types(page=page, per_page=per_page)
    except ValueError as e:
        return jsonify({"error": str(e)}), 400

    # Cuando tengamos vue vamos a usar API con: return jsonify(resultado), 200
    #Ahora usamos Jinja con render_template devolviendo una página HTML
    return render_template(
        "generalSettings/personnel_types.html", # retorna el template de personnel_types.html
        personnel_types=resultado["personnel_types"], # retorna el listado de tipos de personal
        pagination=resultado["pagination"], # retorna la información de paginacion
    )