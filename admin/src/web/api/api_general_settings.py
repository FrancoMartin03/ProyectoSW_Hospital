"""Configuración pública y catálogos generales de la API.

Reutiliza generalSettingsService, el mismo de las pantallas privadas.
La configuración pública informa el horario de corte, el mantenimiento, los registros por página y los horarios de comidas.
Los catálogos de menú y personal conservan autenticación y permisos.
"""
from http import HTTPStatus

from flask import Blueprint, jsonify

from src.core.services.generalSettingsService import generalSettingsService
from src.core.validators.configurationValidator import COMIDAS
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


@general_settings_api_bp.get("/configuration")
def get_configuration():
    """Devuelve los parámetros públicos actuales del sistema."""
    config = generalSettingsService.get_system_configuration()
    response = jsonify({
        "horario_corte": config.horario_corte.strftime("%H:%M"),
        "maintenance_mode": config.maintenance_mode,
        "maintenance_message": config.maintenance_message,
        "per_page": config.per_page,
        "horarios_comidas": {
            comida: {
                "desde": getattr(config, f"{comida}_desde").strftime("%H:%M"),
                "hasta": getattr(config, f"{comida}_hasta").strftime("%H:%M"),
            }
            for comida in COMIDAS
        },
    })
    response.headers["Cache-Control"] = "no-store"
    return response, HTTPStatus.OK
