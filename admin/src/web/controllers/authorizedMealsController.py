from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from src.core.enums.tipoComida_enum import TipoComida
from src.core.services import userService
from src.core.services.authorizedMealsService import MealsService
from src.web.handlers.permisos import permission_required

meals_bp = Blueprint('meals', __name__, url_prefix='/api/authorized-meals')

@meals_bp.route('/', methods=['GET'])
@permission_required('ver_comidas_autorizadas')
def index():
    """Listar meals autorizadas con filtros y paginación máx 25"""
    if session.get("user_id") is None:
            return redirect(url_for("auth.login_form"))

    page = max(request.args.get('page', 1, type=int), 1)
    per_page = 25
    filters = {
        "fecha_autorizada": request.args.get("fecha_autorizada", ""),
        "dni": request.args.get("dni", ""),
        "nombre_apellido": request.args.get("nombre_apellido", ""),
        "sector": request.args.get("sector", ""),
        "tipo_comida": request.args.get("tipo_comida", ""),
    }

    try:
        resultado = MealsService.get_paginated_meals(page=page, per_page=per_page, filters=filters)
        #usar sectorsService para obtener los sectores, y que deliveryController y authMealController obtengan los sectores desde ahí
        tipos_comida = [tipo.value for tipo in TipoComida]
    except ValueError as e:
        return redirect(url_for(""))
    return render_template(
         "authorized_meals.html",
         comidas=resultado["solicitudesComidas"],
         pagination=resultado,
         filters=filters,
         sectores=sectores,
         tipos_comida=tipos_comida,
    )

@meals_bp.route('/<int:person_id>',methods=['GET'])
def by_person(person_id):
    """Listar meals autorizadas para person_id"""

