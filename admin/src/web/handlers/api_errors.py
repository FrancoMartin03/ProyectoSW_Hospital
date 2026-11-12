"""Traduce las excepciones de dominio a respuestas JSON para los endpoints de la API."""
import logging

from flask import jsonify
from werkzeug.exceptions import HTTPException

from src.core.excepciones.excepciones import AppError

logger = logging.getLogger(__name__)

MENSAJES_HTTP = {
    400: "La solicitud es inválida.",
    401: "Debe iniciar sesión para acceder a este recurso.",
    403: "No tiene permisos para realizar esta operación.",
    404: "El recurso solicitado no existe.",
    405: "El método no está permitido para esta URL.",
    415: "El formato del cuerpo de la solicitud no es válido. Envíe JSON.",
}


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
        mensaje = MENSAJES_HTTP.get(error.code, "No se pudo procesar la solicitud.")
        return jsonify({"status": error.code, "error": mensaje}), error.code

    @blueprint.errorhandler(Exception)
    def manejar_error_inesperado(error):
        """Registra el error completo en el log y devuelve un 500 genérico, sin detalles internos."""
        logger.exception("Error inesperado en la API")
        return jsonify({"status": 500,
                        "error": "Ocurrió un error interno. Intentá nuevamente más tarde."}), 500
