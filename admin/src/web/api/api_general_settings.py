"""API JSON de los catálogos de Configuración general: tipos de menú y tipos de personal.

Reutiliza generalSettingsService, el mismo de las pantallas Jinja. Los catálogos son chicos
(el tipo de menú es un enum), así que se devuelve la primera página de 25 como lista completa.
Cada ítem tiene la misma forma que en /api/personnel/metadata: {id, nombre}.
"""
from http import HTTPStatus

from flask import Blueprint, jsonify

from src.core.services.generalSettingsService import generalSettingsService
from src.web.api.decorators import permission_required, token_required
from src.web.handlers.api_errors import registrar_errores_api

general_settings_api_bp = Blueprint("general_settings_api", __name__, url_prefix="/api")
registrar_errores_api(general_settings_api_bp)


@general_settings_api_bp.get("/menu-types")
@token_required
@permission_required("ver_configuracion_general")
def get_menu_types():
    """Devuelve los tipos de menú para los filtros del portal."""
    resultado = generalSettingsService.get_paginated_menu_types(page=1, per_page=25)
    return jsonify({
        "menu_types": [{"id": m.tipo_menu_id, "nombre": m.nombre} for m in resultado["menu_types"]]
    }), HTTPStatus.OK


@general_settings_api_bp.get("/personnel-types")
@token_required
@permission_required("ver_configuracion_general")
def get_personnel_types():
    """Devuelve los tipos de personal (el portal busca el de Residente)."""
    resultado = generalSettingsService.get_paginated_personnel_types(page=1, per_page=25)
    return jsonify({
        "personnel_types": [{"id": t.tipo_persona_id, "nombre": t.TipoPersona} for t in resultado["personnel_types"]]
    }), HTTPStatus.OK
