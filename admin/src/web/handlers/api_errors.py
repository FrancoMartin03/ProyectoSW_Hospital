"""Traduce las excepciones de dominio a respuestas JSON para los endpoints de la API."""
import logging

from flask import jsonify
from werkzeug.exceptions import HTTPException

from src.core.excepciones.excepciones import AppError

logger = logging.getLogger(__name__)


def registrar_errores_api(blueprint):
    """Registra en el blueprint el manejo uniforme de AppError como JSON."""

    @blueprint.errorhandler(AppError)
    def manejar_app_error(error):
        """Devuelve el error con su código HTTP y el formato común de la API."""
        cuerpo = {"status": int(error.status_code), "error": error.mensaje}
        if error.campos:
            cuerpo["campos"] = error.campos
        if error.detalle:
            cuerpo["detalle"] = error.detalle
        logger.info("%s %s", int(error.status_code), error.mensaje)
        return jsonify(cuerpo), error.status_code

    @blueprint.errorhandler(HTTPException)
    def manejar_http_exception(error):
        """Devuelve en JSON los errores HTTP de Flask/Werkzeug (405, abort(...), etc.)."""
        return jsonify({"status": error.code, "error": error.description}), error.code

    @blueprint.errorhandler(Exception)
    def manejar_error_inesperado(error):
        """Registra el error completo en el log y devuelve un 500 genérico, sin detalles internos."""
        logger.exception("Error inesperado en la API")
        return jsonify({"status": 500,
                        "error": "Ocurrió un error interno. Intentá nuevamente más tarde."}), 500
