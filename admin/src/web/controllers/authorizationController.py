from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from src.core.services import userService


authorizations_bp = Blueprint('authorizations', __name__, url_prefix='/api/authorizations')

