from flask import Blueprint, request, session, jsonify, render_template, redirect, url_for, flash
from dataclasses import asdict
from src.core.services.userService import UserService
from src.core.DTOs.user_dto import UserCreateDTO, UserUpdateDTO
from src.core.excepciones.excepciones import AppError
from src.web.handlers.permisos import permission_required
from src.web.handlers.pagination import parse_page_size

users_bp = Blueprint('users', __name__, url_prefix='/api/admin/users')

@users_bp.route('/', methods=['GET'])
@permission_required('gestionar_usuarios')
def index():
    """
    Lista los usuarios del sistema de forma paginada aplicando filtros opcionales.
    """
    page = request.args.get('page', 1, type=int)
    per_page = parse_page_size(request.args.get('per_page', 25))
    
    estado = request.args.get('enabled')
    enabled_val = True if estado is None or estado.lower() == 'true' else (False if estado.lower() == 'false' else None)

    filtros = {
        'email': request.args.get('email'),
        'nombre': request.args.get('nombre'),
        'dni': request.args.get('dni'),
        'habilitado': enabled_val,
        'role': request.args.get('role'),
        'sector_id': request.args.get('sector_id', type=int),
        'sort_by': request.args.get('sort_by', 'fechaCreacion'),
        'direction': request.args.get('direction', 'desc')
    }

    resultado = UserService.get_paginated_users(page=page, per_page=per_page, filters=filtros)
    sectores = UserService.get_all_sectors()

    query_args = request.args.to_dict()
    query_args.pop('page', None)
    query_args.pop('per_page', None)
    return render_template(
        'users/index.html',
        usuarios=resultado['users'],
        pagination=resultado,
        sectores=sectores,
        per_page=per_page,
        query_args=query_args,
    )

@users_bp.route('/<int:user_id>', methods=['GET'])
@permission_required('gestionar_usuarios')
def get_personnel(user_id):
    """
    Obtiene la información detallada de un usuario específico según su ID.
    """
    try:
        UserService.get_user_by_id(user_id)
        return redirect(url_for('users.index'))
    except AppError as e:
        error_json = {"error": e.mensaje, "status": e.status_code}
        print(f"[API CONSOLE LOG] {e.status_code} error {error_json}")
        flash(e.mensaje, "warning")
        return redirect(url_for('users.index'))

@users_bp.route('/new-user', methods=['POST'])
@permission_required('gestionar_usuarios')
def create():   
    """
    Procesa el formulario de creación de un nuevo usuario en el sistema.
    """
    info_user = request.form
    try:
        create_dto = UserCreateDTO.from_dict(info_user)
        new_user_dto = UserService.create_user(create_dto)

        code_json = asdict(new_user_dto)
        print(f"[API CONSOLE LOG] 200 OK: {code_json}")

        flash("¡Usuario creado con éxito!", "success")
        return redirect(url_for('users.index'))
        
    except AppError as e:
        error_payload = {"error": e.mensaje, "status": e.status_code}
        print(f"[API CONSOLE LOG] {e.status_code} Bad Request: {error_payload}")
        flash(e.mensaje, "danger")
        return redirect(url_for('users.index'))

@users_bp.route('/<int:user_id>/edit', methods=['POST', 'PUT'])
@permission_required('gestionar_usuarios')
def update(user_id):
    """
    Actualiza la información de un usuario existente.
    """
    info_user = request.form

    try:
        update_dto = UserUpdateDTO.from_dict(info_user)
        updated_user_dto = UserService.update_user(user_id, update_dto)        

        code_json = asdict(updated_user_dto)
        print(f"[API CONSOLE LOG] 200 OK: {code_json}")

        flash("¡Usuario actualizado correctamente!", "success")
        return redirect(url_for('users.index'))
    
    except AppError as e:
        error_payload = {"error": e.mensaje, "status": e.status_code}
        print(f"[API CONSOLE LOG] {e.status_code} Error: {error_payload}")
        flash(e.mensaje, "danger")
        return redirect(url_for('users.index'))

@users_bp.route('/<int:user_id>/toggle-status', methods=['POST'])
@permission_required('gestionar_usuarios')
def toggle_status(user_id):
    """
    Alterna el estado de habilitación de un usuario.
    """
    try:
        user_dto = UserService.toggle_user_status(user_id)
        success_payload = {
            "message": "Estado actualizado con éxito",
            "status": 200,
            "user": asdict(user_dto)
        }
        print(f"[API CONSOLE LOG] 200 OK: {success_payload}")

        flash("Estado actualizado con éxito", "success")
        return redirect(url_for('users.index'))

    except AppError as e:
        error_payload = {"error": e.mensaje, "status": e.status_code}
        print(f"[API CONSOLE LOG] {e.status_code} Error: {error_payload}")
        flash(e.mensaje, "danger")
        return redirect(url_for('users.index'))

@users_bp.route('/<int:user_id>/delete', methods=['POST', 'DELETE'])
@permission_required('gestionar_usuarios')
def delete(user_id):
    """
    Elimina un usuario del sistema de forma definitiva o aplica desactivación lógica.
    """
    try:
        resultado = UserService.delete_user(user_id)
        if resultado["status"] == "deleted":
            success_payload = {
                "message": "Usuario eliminado definitivamente con éxito.",
                "status": 200,
                "result": resultado
            }
            print(f"[API CONSOLE LOG] 200 OK: {success_payload}")
            flash("Usuario eliminado definitivamente con éxito.", "success")
        else:
            warning_payload = {
                "message": "El usuario tiene registros asociados; se ha aplicado desactivación lógica.",
                "status": 200,
                "result": resultado
            }
            print(f"[API CONSOLE LOG] 200 OK: {warning_payload}")
            flash("El usuario tiene registros asociados; se ha aplicado desactivación lógica.", "warning")
            
        return redirect(url_for('users.index'))
    except AppError as e:
        error_payload = {"error": e.mensaje, "status": e.status_code}
        print(f"[API CONSOLE LOG] {e.status_code} Error: {error_payload}")
        flash(e.mensaje, "danger")
        return redirect(url_for('users.index'))