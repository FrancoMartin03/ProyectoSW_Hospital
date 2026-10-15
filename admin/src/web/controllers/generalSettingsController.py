from src.core.services.generalSettingsService import generalSettingsService
from src.web.handlers.permisos import permission_required
from flask import Blueprint, jsonify, render_template, request, session
from src.web.handlers.pagination import parse_page_size

# en el doc de la consigna en realidad los endpoints son:
# GET /api/sectors ; GET /api/sectors/{sector_id} ; GET /api/menu-types y GET /api/personnel-types
# Los dos primeros podrÃ­an ir directamente a lo que hizo Cris
generalSettings_bp = Blueprint("generalSettings", __name__, url_prefix="/api/v1/") 

#(Jefe de Servicio, Servicio de AlimentaciÃ³n, Sector Comedor);
# se usa para poblar los combos de selecciÃ³n de menÃº y funcionalidades que lo requieran . 
@generalSettings_bp.route("/menu-types", methods=["GET"])
@permission_required("ver_configuracion_general")
def get_menu_types():
    page = request.args.get("page", 1, type=int)
    per_page = parse_page_size(request.args.get("per_page", 25))

    try:
        resultado = generalSettingsService.get_paginated_menu_types(page=page, per_page=per_page)
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    
    return render_template(
        "gralSettings/menu_types.html", # retorna el template de menu_types.html
        menu_types=resultado["menu_types"], # retorna el listado de tipos de menÃº
        pagination=resultado["pagination"], # retorna la informaciÃ³n de paginacion 
    )


#Rol(es): cualquier usuario autenticado de las tres interfaces operativas.
# (Jefe de Servicio, Servicio de AlimentaciÃ³n, Sector Comedor);
#Salida: listado completo de tipos de personal predefinidos
@generalSettings_bp.route("/personnel-types", methods=["GET"])
@permission_required("ver_configuracion_general")
def get_personnel_types():
    page = request.args.get("page", 1, type=int)        
    per_page = parse_page_size(request.args.get("per_page", 25))

    try:
        resultado = generalSettingsService.get_paginated_personnel_types(page=page, per_page=per_page)
    except ValueError as e:
        return jsonify({"error": str(e)}), 400

    # Cuando tengamos vue vamos a usar API con: return jsonify(resultado), 200
    #Ahora usamos Jinja con render_template devolviendo una pÃ¡gina HTML
    return render_template(
        "gralSettings/personnel_types.html", # retorna el template de personnel_types.html
        personnel_types=resultado["personnel_types"], # retorna el listado de tipos de personal
        pagination=resultado["pagination"], # retorna la informaciÃ³n de paginacion
    )
