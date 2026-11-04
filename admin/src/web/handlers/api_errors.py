"""Traduce las excepciones de dominio a respuestas JSON para los endpoints de la API."""
import logging

from flask import jsonify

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
