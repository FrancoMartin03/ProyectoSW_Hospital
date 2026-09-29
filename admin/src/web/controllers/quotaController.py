from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from src.core.services import userService


quotes_bp = Blueprint('quotes', __name__, url_prefix='/api/quotes')

