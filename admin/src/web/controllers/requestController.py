from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from src.core.services import userService


requests_bp = Blueprint('requests', __name__, url_prefix='/api/requests')

