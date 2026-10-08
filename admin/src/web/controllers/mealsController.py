from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from src.core.services import userService


meals_bp = Blueprint('meals', __name__, url_prefix='/api/authorized-meals')

@meals_bp.route('/', methods=['GET'])
def index():
    """Listar meals autorizadas con filtros y paginación máx 25"""

@meals_bp.route('/<int:person_id>',methods=['GET'])
def by_person(person_id):
    """Listar meals autorizadas para person_id"""

