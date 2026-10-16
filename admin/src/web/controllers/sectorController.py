from flask import Blueprint, render_template, request, jsonify, session, redirect, flash, url_for
from src.web.handlers.permisos import permission_required, check_permission
from src.web.handlers.pagination import parse_page_size
from src.core.modelos.users.user import Usuario
from src.core.modelos.users.rol import Rol
from src.core.services.sectorService import SectorService
from src.core.services.userService import UserService
from src.core.DTOs.sector_dto import SectorCreateDTO, SectorUpdateDTO
from datetime import date
from sqlalchemy import func, select 
from src.core.database import db

sector_bp = Blueprint('sector', __name__, url_prefix='/api/sectors')

@sector_bp.route('/create', methods=['GET','POST'])
@permission_required('crear_sector')
def create():
    # obtengo los jefes de servicio sin sector asignado
    jefes_disponibles = SectorService.get_jefes_disponibles()
    
    if request.method == 'POST':
        info_sector = request.form
        # obtengo la lista de jefes de la seleccion multiple
        jefes_ids = request.form.getlist('jefes_ids')
        try:
            create_dto = SectorCreateDTO.from_dict(info_sector, jefes_ids=jefes_ids)
            new_sector_dto = SectorService.create_sector(create_dto)
            
            success_payload = {"message": f"Sector '{new_sector_dto.nomb}' creado exitosamente.", "status": 201, "sector_id": getattr(new_sector_dto, 'sector_id', None)}
            print(f"[API CONSOLE LOG] 201 Created: {success_payload}")

            # da mensaje de exito y redirige a pantalla de sectores
            flash(f"Sector '{new_sector_dto.nomb}' creado exitosamente.", "success")
            # ahora vuelvo a obtener los jefes para cuando se vuelva a hacer el render template
            jefes_actualizados = SectorService.get_jefes_disponibles()
            return render_template('sectors/crear_sector.html', form_data={}, jefes_disponibles=jefes_actualizados) # vuelvo a la misma pag con los input limpios
        except ValueError as err:
            error_payload = {"error": str(err), "status": 400}
            print(f"[API CONSOLE LOG] 400 Bad Request: {error_payload}")

            flash(str(err), 'danger')
            return redirect(url_for('sector.index'))
            
    return render_template('sectors/crear_sector.html', form_data={}, jefes_disponibles=jefes_disponibles, jef_seleccionado=[])

@sector_bp.route('/<int:sector_id>/edit', methods=['POST', 'PUT'])
@permission_required('editar_sector')
def update(sector_id):
    info_user = request.form
    jefes_ids = request.form.getlist('jefes_ids')
    try:
        update_dto = SectorUpdateDTO.from_dict(sector_id, info_user, jefes_ids=jefes_ids)
        update_sector_dto = SectorService.update_sector(update_dto)

        if not update_sector_dto:
            error_payload = {"error": "Sector no encontrado.", "status": 404}
            print(f"[API CONSOLE LOG] 404 Not Found: {error_payload}")

            flash("Sector no encontrado.", "warning")
            return redirect(url_for('sector.index'))
        
        success_payload = {"message": "Sector modificado correctamente", "status": 200, "sector_id": sector_id}
        print(f"[API CONSOLE LOG] 200 OK: {success_payload}")

        flash("Sector modificado correctamente", "success")
        return redirect(url_for('sector.get_sector', sector_id=sector_id))
    except ValueError as err:
        error_payload = {"error": str(err), "status": 400}
        print(f"[API CONSOLE LOG] 400 Bad Request: {error_payload}")

        flash(str(err), "danger")
        return redirect(url_for('sector.get_sector', sector_id=sector_id))


@sector_bp.route('/', methods=['GET'])
@permission_required('listar_sectores') 
def index():
    """obtener el listado de sectores"""
    estado = request.args.get('estado', 'activo').strip().lower()  # Por defecto muestra los activos
    if estado == 'todos': 
        estado_bool = None
    else:
        estado_bool = True

    # Filtro Nombre
    nombre = request.args.get('nombre', '').strip()
    # Filtro Jefe de Servicio
    jefe_id = request.args.get('jefe_id', type=int)

    # parametros para ordenar
    order_by = request.args.get('order_by', 'nombre').strip().lower()
    order_dir = request.args.get('order_dir', 'asc').strip().lower()

    if order_by not in ['nombre', 'fechacreacion']:
        order_by = 'nombre'
    if order_dir not in ['asc', 'desc']:
        order_dir = 'asc'
    
    page = max(request.args.get('page', 1, type=int), 1)
    per_page = parse_page_size(request.args.get('per_page', 25))
    filters = {
        "estado": estado_bool,
        'nombre': nombre if nombre else None,
        'jefe_id': jefe_id if jefe_id else None
    }
    query_args = {"estado": estado}
    if nombre:
        query_args["nombre"] = nombre
    if jefe_id:
        query_args["jefe_id"] = jefe_id
    try:
        result = SectorService.get_sectors(page=page, per_page=per_page, filters=filters, order_by=order_by, order_dir=order_dir)
        consulta_jefes = (
                select(Usuario)
                .join(Usuario.rol)
                .where(func.trim(func.lower(Rol.nombre)) == 'jefe de servicio')
                .order_by(Usuario.nombreCompleto.asc())
            )
        todos_los_jefes = db.session.scalars(consulta_jefes).all()

        success_payload = {"message": "Listado de sectores obtenido con éxito.", "status": 200, "total": len(result.get("sectores", []))}
        print(f"[API CONSOLE LOG] 200 OK: {success_payload}")

    except Exception as err: 
        error_payload = {"error": str(err), "status": 500}
        print(f"[API CONSOLE LOG] 500 Internal Error: {error_payload}")

        flash(str(err), 'danger')
        return redirect(url_for('home'))
        
    return render_template('sectors/index.html', sectores=result["sectores"], pagination=result, estado_actual=estado, has_permission=check_permission, 
                           nombre_actual=nombre, jefe_actual=jefe_id, jefes_filtro=todos_los_jefes, order_by=order_by, order_dir=order_dir,
                           per_page=per_page, query_args=query_args)

@sector_bp.route('/<int:sector_id>', methods=['GET'])
@permission_required('listar_sector_especifico')   
def get_sector(sector_id):
    """obtener un sector específico"""
    try:
        sector_dto = SectorService.get_sector_by_id(sector_id)
    except ValueError as err:
        error_payload = {"error": str(err), "status": 404}
        print(f"[API CONSOLE LOG] 404 Not Found: {error_payload}")

        flash(str(err), "warning")
        return redirect(url_for('sector.index'))
    
    if sector_dto is None:
        error_payload = {"error": "Sector no encontrado.", "status": 404}
        print(f"[API CONSOLE LOG] 404 Not Found: {error_payload}")

        flash("Sector no encontrado", "warning")
        return redirect(url_for('sector.index'))

    success_payload = {"message": "Sector obtenido con éxito.", "status": 200, "sector_id": sector_id}
    print(f"[API CONSOLE LOG] 200 OK: {success_payload}")

    # voy a hacer que se obtengan los jefes si se tiene permiso para editar
    jefes_candidatos = []
    jefes_actuales_ids = []
    if check_permission('editar_sector'):
        jefes_candidatos = SectorService.get_jefes_para_edicion(sector_id)
        jefes_actuales_ids = [j.user_id for j in sector_dto.jefes]

    return render_template('sectors/sector_detallado.html', sector=sector_dto, jefes_disponibles=jefes_candidatos, selected_jefes=jefes_actuales_ids, has_permission=check_permission)

@sector_bp.route('/<int:sector_id>/personnel', methods=['GET'])
@permission_required('ver_personal_sector')
def get_sector_personnel(sector_id):
    usuario_id = session.get('user_id')
    usuario = UserService.get_user_by_id(usuario_id)

    if usuario.role_name == "Jefe de Servicio":
        if usuario.sector_id != sector_id:
            error_payload = {"error": "Usted no es jefe de servicio de este sector", "status": 403}
            print(f"[API CONSOLE LOG] 403 Forbidden: {error_payload}")

            flash("Usted no es jefe de servicio de este sector", "warning")
            return redirect(url_for('home'))
            
    try:
        if SectorService.get_sector_by_id(sector_id) == None:
            error_payload = {"error": "El sector solicitado no existe.", "status": 404}
            print(f"[API CONSOLE LOG] 404 Not Found: {error_payload}")

            flash("El sector solicitado no existe.", "warning")
            return redirect(url_for("home"))
    except ValueError as err:
        error_payload = {"error": str(err), "status": 400}
        print(f"[API CONSOLE LOG] 400 Bad Request: {error_payload}")

        flash(str(err), "danger")
        return redirect(url_for("home"))
    
    fecha = request.args.get('fecha')
    if fecha == None:
        fecha = date.today().strftime("%Y-%m-%d")

    page = max(request.args.get('page', 1, type=int), 1)
    per_page = parse_page_size(request.args.get('per_page', 25))
    filters = {
        "sector": sector_id,
        "fecha": fecha
    }
    try:
        result = SectorService.get_sector_personnel(page=page, per_page=per_page, filters=filters)
        
        success_payload = {"message": "Personal del sector obtenido con éxito.", "status": 200, "sector_id": sector_id}
        print(f"[API CONSOLE LOG] 200 OK: {success_payload}")

    except ValueError as err:
        error_payload = {"error": str(err), "status": 400}
        print(f"[API CONSOLE LOG] 400 Bad Request: {error_payload}")

        flash(str(err), "warning")
        return redirect(url_for('home'))

    return render_template('sectors/personal_sector.html', personal=result)

@sector_bp.route('/<int:sector_id>/delete', methods=['POST','DELETE'])
@permission_required('eliminar_sector')
def delete(sector_id):
    try:
        resultado = SectorService.delete_sector(sector_id)
        if not resultado:
            error_payload = {"error": "Sector no encontrado", "status": 404}
            print(f"[API CONSOLE LOG] 404 Not Found: {error_payload}")

            flash("Sector no encontrado", "danger")
            return redirect(url_for('sector.index'))
            
        if resultado.get("accion") == "eliminado":
            success_payload = {"message": "El sector ha sido eliminado definitivamente.", "status": 200, "result": resultado}
            print(f"[API CONSOLE LOG] 200 OK: {success_payload}")

            flash("El sector ha sido eliminado definitivamente.", "success")
        elif resultado.get("accion") == "desactivado":
            success_payload = {"message": "El sector ha sido desactivado.", "status": 200, "result": resultado}
            print(f"[API CONSOLE LOG] 200 OK: {success_payload}")

            flash(" El sector ha sido desactivado.")
    except ValueError as err:
        error_payload = {"error": str(err), "status": 400}
        print(f"[API CONSOLE LOG] 400 Bad Request: {error_payload}")

        flash(str(err), "danger")
        
    return redirect(url_for('sector.get_sector', sector_id=sector_id))