from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from src.web.services import userService


delivery_bp = Blueprint('deliveries', __name__, url_prefix='/api/deliveries')

