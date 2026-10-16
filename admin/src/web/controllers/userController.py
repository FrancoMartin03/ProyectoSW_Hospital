from flask import Blueprint, request, session, jsonify, render_template, redirect, url_for, flash
from dataclasses import asdict
from src.core.services.userService import UserService
from src.core.DTOs.user_dto import UserCreateDTO, UserUpdateDTO
from src.web.handlers.permisos import permission_required
from src.web.handlers.pagination import parse_page_size

users_bp = Blueprint('users', __name__, url_prefix='/api/admin/users')

@users_bp.route('/', methods=['GET'])
@permission_required('gestionar_usuarios')                  #usamos el decorador que valida si el usuario logueado tiene ese permiso
def index():
    """
    Lista los usuarios del sistema de forma paginada aplicando filtros opcionales
    de búsqueda (email, nombre, DNI, estado, rol, sector y ordenamiento),
    renderizando la vista principal de gestión de usuarios en HTML.
    """
    page = request.args.get('page', 1, type=int)
    per_page = parse_page_size(request.args.get('per_page', 25))
    
    estado = request.args.get('enabled')
    enabled_val = True
    if estado is not None:
        if estado.lower() == 'false': enabled_val = False
        elif estado.lower() == 'true': enabled_val = True
        else: enabled_val = None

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
    # guarda los sectores que esten almacenados para usarlos en el select del front en el modal de crear usuario
    sectores = UserService.get_all_sectors()

    # renderiza la pagina html de manejo de usuarios, es decir todo el CRUD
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
    
    # lo dejo comentado para la siguiente etapa que usamos el front independiente con VUE.JS 
    # entonces deberiamos devolver un JSON en lugar de renderizar el HTML 
    # return jsonify({
    #     "total": resultado["total"],
    #     "pages": resultado["pages"],
    #     "current_page": resultado["current_page"],
    #     "users": [asdict(u) for u in resultado["users"]]
    # }), 200

@users_bp.route('/<int:user_id>', methods=['GET'])
@permission_required('gestionar_usuarios')
def get_personnel(user_id):
    """
    Obtiene la información detallada de un usuario específico según su ID.
    Redirige al listado principal informando si no es encontrado.
    """

    user_dto = UserService.get_user_by_id(user_id)
    if not user_dto:
        error_json = {"error", "Usuario no encontrado", "status", 404}
        print(f"[API CONSOLE LOG] 404 not found {error_json}")

        flash("Usuario no encontrado", "warning")
        return redirect(url_for('users.index'))

    return redirect(url_for('users.index'))
    #return jsonify(asdict(user_dto)), 200

@users_bp.route('/new-user', methods=['POST'])
@permission_required('gestionar_usuarios')
def create():   
    """
    Procesa el formulario de creación de un nuevo usuario en el sistema,
    validando los datos recibidos mediante DTOs y registrándolo en la base de datos.
    """
    # en la prox etapa seria: info_user = request.get_json(silent=True)     
    info_user =  request.form
    try:
        create_dto = UserCreateDTO.from_dict(info_user)
        new_user_dto = UserService.create_user(create_dto)  #se retorna el dto, que en este caso no se usa

        code_json = asdict(new_user_dto)
        print(f"[API CONSOLE LOG] 200 OK: {code_json}")

        # redirige a la pantalla de gestion de usuario
        flash("¡Usuario creado con éxito!", "success")
        return redirect(url_for('users.index'))
        
       
    except ValueError as e:
        flash(str(e), "danger")             #captura el error de userService y lo pasa como alerta
        return redirect(url_for('users.index'))
        #return jsonify({"error": str(e)}), 400
    except Exception as e:
        flash("Error interno al crear el usuario.", "danger")
        return redirect(url_for('users.index'))
        #return jsonify({"error": "Error interno al crear el usuario."}), 500       

@users_bp.route('/<int:user_id>/edit', methods=['POST', 'PUT'])
@permission_required('gestionar_usuarios')
def update(user_id):
    """
    Actualiza la información de un usuario existente identificado por su ID
    a partir de los datos enviados en el formulario.
    """
    # en la prox etapa seria: info_user = request.get_json(silent=True)     
    info_user =  request.form

    try:
        update_dto = UserUpdateDTO.from_dict(info_user)                     #manda a actualizar al servicio
        updated_user_dto = UserService.update_user(user_id, update_dto)        

        #si en el servicio no se encontro el usuario, devuelve error
        if not updated_user_dto:
            error_json = {"error", "Usuario no encontrado", "status", 404}
            print(f"[API CONSOLE LOG] 404 not found {error_json}")

            flash("Usuario no encontrado.", "warning")
            return redirect(url_for('users.index'))
            #return jsonify({"error": "Usuario no encontrado."}), 404

        code_json = asdict(updated_user_dto)
        print(f"[API CONSOLE LOG] 200 OK: {code_json}")

        flash("¡Usuario actualizado correctamente!", "success")
        return redirect(url_for('users.index'))
    
    except ValueError as e:
        error_payload = {"error": str(e), "status": 400}
        print(f"[API CONSOLE LOG] 400 Bad Request: {error_payload}")

        flash(str(e), "danger")                         # Se obtiene el error del servicio
        return redirect(url_for('users.index'))

@users_bp.route('/<int:user_id>/toggle-status', methods=['POST'])
@permission_required('gestionar_usuarios')
def toggle_status(user_id):
    """
    Alterna el estado de habilitación (activo/inactivo) de un usuario
    específico según su ID.
    """
    try:
        user_dto = UserService.toggle_user_status(user_id)
        if not user_dto:            
            # JSON y código de error para la consola (404 Not Found)
            error_payload = {"error": "Usuario no encontrado.", "status": 404}
            print(f"[API CONSOLE LOG] 404 Not Found: {error_payload}")

            flash("Usuario no encontrado.", "warning")
            return redirect(url_for('personnel.index'))

        # JSON y código de éxito para la consola (200 OK)
        success_payload = {
            "message": "Estado actualizado con éxito",
            "status": 200,
            "user": asdict(user_dto)
        }
        print(f"[API CONSOLE LOG] 200 OK: {success_payload}")

        flash("Estado actualizado con éxito", "success")
        return redirect(url_for('users.index'))

    except ValueError as e:
        # JSON y código de error para la consola (400 Bad Request)
        error_payload = {"error": str(e), "status": 400}
        print(f"[API CONSOLE LOG] 400 Bad Request: {error_payload}")

        flash(str(e), "danger")
        return redirect(url_for('users.index'))

@users_bp.route('/<int:user_id>/delete', methods=['POST', 'DELETE'])
@permission_required('gestionar_usuarios')
def delete(user_id):
    """
    Elimina un usuario del sistema de forma definitiva o aplica desactivación
    lógica en caso de poseer registros asociados.
    """
    resultado = UserService.delete_user(user_id)
    if not resultado:
        # JSON y código de error para la consola (404 Not Found)
        error_payload = {"error": "Usuario no encontrado.", "status": 404}
        print(f"[API CONSOLE LOG] 404 Not Found: {error_payload}")

        flash("Usuario no encontrado.", "danger")
        return redirect(url_for('users.index'))

    if resultado["status"] == "deleted":
        # JSON y código de éxito para la consola (200 OK)
        success_payload = {
            "message": "Usuario eliminado definitivamente con éxito.",
            "status": 200,
            "result": resultado
        }
        print(f"[API CONSOLE LOG] 200 OK: {success_payload}")

        flash("Usuario eliminado definitivamente con éxito.", "success")
    else:
        # JSON y código para la consola cuando se aplica desactivación lógica (200 OK)
        warning_payload = {
            "message": "El usuario tiene registros asociados; se ha aplicado desactivación lógica.",
            "status": 200,
            "result": resultado
        }
        print(f"[API CONSOLE LOG] 200 OK: {warning_payload}")

        flash("El usuario tiene registros asociados; se ha aplicado desactivación lógica.", "warning")
        
    return redirect(url_for('users.index'))