from src.core.services.generalSettingsService import generalSettingsService
from src.web.handlers.permisos import permission_required
from flask import Blueprint, jsonify, render_template, request, session, flash, redirect, url_for, abort
from src.web.handlers.pagination import parse_page_size, PAGE_SIZE_OPTIONS
from src.core.validators.configurationValidator import COMIDAS
from src.core.modelos.configuracion.configuration import SystemConfiguration
from src.core.excepciones.excepciones import ValidationError

# en el doc de la consigna en realidad los endpoints son:
# GET /api/sectors ; GET /api/sectors/{sector_id} ; GET /api/menu-types y GET /api/personnel-types
# Los dos primeros podrían ir directamente a lo que hizo Cris
generalSettings_bp = Blueprint("generalSettings", __name__, url_prefix="/settings") 

#(Jefe de Servicio, Servicio de Alimentación, Sector Comedor);
# se usa para poblar los combos de selección de menú y funcionalidades que lo requieran . 
@generalSettings_bp.route("/menu-types", methods=["GET"])
@permission_required("ver_configuracion_general")
def get_menu_types():
    page = request.args.get("page", 1, type=int)
    per_page = parse_page_size(request.args.get("per_page", 25))

    try:
        resultado = generalSettingsService.get_paginated_menu_types(page=page, per_page=per_page)
        
        success_payload = {
            "message": "Tipos de menú obtenidos con éxito.",
            "status": 200,
            "total_registros": len(resultado.get("menu_types", []))
        }
        print(f"[API CONSOLE LOG] 200 OK: {success_payload}")

    except ValueError as exc:
        error_payload = {"error": str(exc), "status": 400}
        print(f"[API CONSOLE LOG] 400 Bad Request: {error_payload}")

        if request.headers.get('Accept') == 'application/json' or request.is_json:
            return jsonify({"error": str(exc)}), 400
        
        flash("No se pudieron obtener los tipos de menú: " + str(exc), "danger")
        return redirect(url_for('home'))
    
    return render_template(
        "gralSettings/menu_types.html", # retorna el template de menu_types.html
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
    per_page = parse_page_size(request.args.get("per_page", 25))

    try:
        resultado = generalSettingsService.get_paginated_personnel_types(page=page, per_page=per_page)
        
        success_payload = {
            "message": "Tipos de personal obtenidos con éxito.",
            "status": 200,
            "total_registros": len(resultado.get("personnel_types", []))
        }
        print(f"[API CONSOLE LOG] 200 OK: {success_payload}")

    except ValueError as e:
        error_payload = {"error": str(e), "status": 400}
        print(f"[API CONSOLE LOG] 400 Bad Request: {error_payload}")

        if request.headers.get('Accept') == 'application/json' or request.is_json:
            return jsonify({"error": str(e)}), 400

        flash("No se pudieron obtener los tipos de personal: " + str(e), "danger")
        return redirect(url_for('home'))

    # Cuando tengamos vue vamos a usar API con: return jsonify(resultado), 200
    # Ahora usamos Jinja con render_template devolviendo una página HTML
    return render_template(
        "gralSettings/personnel_types.html", # retorna el template de personnel_types.html
        personnel_types=resultado["personnel_types"], # retorna el listado de tipos de personal
        pagination=resultado["pagination"], # retorna la información de paginacion
    )

@generalSettings_bp.route("/maintenance", methods=["GET"])
@permission_required("ver_configuracion_general") 
def maintenance_settings_form():
    """Muestra el formulario para gestionar el modo mantenimiento (Solo Administrador)."""
    config = generalSettingsService.get_system_configuration()
    return render_template(
        "mantenimiento.html",
        config=config
    )

@generalSettings_bp.route("/maintenance", methods=["POST"])
@permission_required("ver_configuracion_general")
def update_maintenance_settings():
    """Procesa el cambio de estado del modo mantenimiento y su mensaje desde el modal."""
    maintenance_mode = True if request.form.get("maintenance_mode") == "on" else False
    maintenance_message = request.form.get("maintenance_message", "").strip()

    if not maintenance_message:
        flash("El mensaje de mantenimiento no puede estar vacío.", "danger")
        return redirect(request.referrer or url_for('home'))

    try:
        generalSettingsService.update_system_configuration(
            maintenance_mode=maintenance_mode,
            maintenance_message=maintenance_message
        )
        flash("Configuración de mantenimiento actualizada con éxito.", "success")
    except ValueError as exc:
        flash(str(exc), "danger")

    return redirect(request.referrer or url_for('home'))

@generalSettings_bp.route("/order-cutoff", methods=["GET"])
@permission_required("ver_configuracion_general")
def order_cutoff_form():
    """Muestra el formulario del horario de corte, la paginación y los horarios de comidas al Administrador."""
    if session.get("role") != "Administrador":
        abort(403)

    config = generalSettingsService.get_system_configuration()

    return render_template(
        "gralSettings/order_cutoff.html",
        horario_corte=config.horario_corte.strftime("%H:%M"),
        config=config,
        comidas=COMIDAS,
        opciones_per_page=PAGE_SIZE_OPTIONS,
    )


@generalSettings_bp.route("/order-cutoff", methods=["POST"])
@permission_required("ver_configuracion_general")
def update_order_cutoff():
    """Guarda el horario de corte, la paginación y los horarios de comidas, y redirige al formulario."""
    if session.get("role") != "Administrador":
        abort(403)

    try:
        generalSettingsService.update_parametros_generales(request.form)
        flash("Configuración actualizada.", "success")
    except ValidationError as error:
        for mensaje in (error.campos or {"general": str(error)}).values():
            flash(mensaje, "danger")

    return redirect(url_for("generalSettings.order_cutoff_form"))