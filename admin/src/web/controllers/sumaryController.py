from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from src.core.services import userService


summary_bp = Blueprint('summary', __name__, url_prefix='/api/summaries')

