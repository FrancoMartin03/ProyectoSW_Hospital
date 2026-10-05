from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from src.core.services import userService


meals_bp = Blueprint('meals', __name__, url_prefix='/api/authorized-meals')

