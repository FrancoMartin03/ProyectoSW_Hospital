from flask import Blueprint, render_template, request, jsonify, session, redirect, flash, url_for
from src.web.handlers.permisos import permission_required, check_permission
from src.web.handlers.pagination import parse_page_size
from src.core.modelos.users.user import Usuario
from src.core.modelos.users.rol import Rol
from src.core.services.sectorService import SectorService
from src.core.services.userService import UserService
from src.core.DTOs.sector_dto import SectorCreateDTO, SectorUpdateDTO
from src.core.validators.sectorValidator import validar_crear_sector
from datetime import date
from sqlalchemy import func, select 
from src.core.database import db
import re

sector_bp = Blueprint('sector', __name__, url_prefix='/api/sectors')

@sector_bp.route('/create', methods=['GET','POST'])
@permission_required('crear_sector') 
def create():
    """aca se crea un sector nuevo, se obtienen los jefes disponibles para asignar a sectores, que es opcional hacerlo
    luego al momento de crear se obtienen los datos ingresados, se crea un dto y se lo envia a la funcion del service
    si se crea correctamente redirige al listado de sectores y en caso de error levanta una excepcion mostrando un flash,
    al momento de entrar devuelve un template para la creacion"""
    # obtengo los jefes de servicio sin sector asignado
    jefes_disponibles = SectorService.get_jefes_disponibles()
    
    if request.method == 'POST':
        datos_form = {
            "nomb": request.form.get("nomb") or request.form.get("nombre"),
            "desc": request.form.get("desc") or request.form.get("descripcion"),
            # obtengo la lista de jefes de la seleccion multiple
            "jefes_ids": request.form.getlist('jefes_ids')
        }
        #valida datos
        datos_normalizados, errores = validar_crear_sector(datos_form)

        if errores:
            mensaje_unificado = " ".join(errores.values()) #todos los errores juntos
            flash(mensaje_unificado, 'danger')
            return redirect(url_for('sector.create'))
        try:
            create_dto = SectorCreateDTO.from_dict(datos_normalizados, jefes_ids=datos_normalizados["jefes_ids"])
            new_sector_dto = SectorService.create_sector(create_dto)
            
            success_payload = {"message": f"Sector '{new_sector_dto.nomb}' creado exitosamente.", "status": 201, "sector_id": getattr(new_sector_dto, 'sector_id', None)}
            print(f"[API CONSOLE LOG] 201 Created: {success_payload}")

            # da mensaje de exito y redirige a pantalla de sectores
            flash(f"Sector '{new_sector_dto.nomb}' creado exitosamente.", "success")
            return redirect(url_for('sector.index'))
            #return jsonify({"success":"sector creado correctamente"}), 200
        except ValueError as err:
            error_payload = {"error": str(err), "status": 400}
            print(f"[API CONSOLE LOG] 400 Bad Request: {error_payload}")

            flash(str(err), 'danger')
            return redirect(url_for('sector.create')) 
            #return jsonofy({"error": error al crear el sector}). 400
    return render_template('sectors/crear_sector.html', form_data={}, jefes_disponibles=jefes_disponibles,jef_seleccionado=[])

@sector_bp.route('/<int:sector_id>/edit', methods=['POST', 'PUT'])
@permission_required('editar_sector')
def update(sector_id):
    """controller para realizar la edicion, se obtienen los datos del formulario para poder realizar la edicion
    luego se crea un dto que se envia al service, si el service devuelve el update dto se muestra un mensaje de exito
    sino un error 404 y si hay un error al validar los datos pasandos al service se levanta un 400"""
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
            #return jsonify({"error": " sector no encontrado"})
        success_payload = {"message": f"Sector '{update_sector_dto.nomb}' creado exitosamente.", "status": 201, "sector_id": getattr(update_sector_dto, 'sector_id', None)}
        print(f"[API CONSOLE LOG] 201 Created: {success_payload}")
        flash("Sector modificado correctamente", "success")
        return redirect(url_for('sector.get_sector', sector_id=sector_id))
        #return jsonify({"success": "sector creado correctamente"}), 200
    except ValueError as err:
        error_payload = {"error": str(err), "status": 400}
        print(f"[API CONSOLE LOG] 400 Bad Request: {error_payload}")

        flash(str(err), "danger")
        return redirect(url_for('sector.get_sector', sector_id=sector_id))
        #return jsonify ({"error": "error al editar el sector"})


@sector_bp.route('/', methods=['GET'])
@permission_required('listar_sectores') 
def index():
    """obtener el listado de sectores, se realiza la validacion de los filtros que se ingresan
    para algunis selects se verifican que esten en opciones validas y para otros que sean de tipos de datos validos
     luego se llama al service con los datos necesarios y se obtiene el listado de sectores, en caso de error se levantan excepciones """
    estados_validos=['activo', 'inactivo', 'todos'] #aca lo uso para ver que se pase una opcion valida por el filtro
    estado_ver =request.args.get('estado')
    if estado_ver is not None: #hacer funcion para casos similares (no llego, no sé pq no me di cuenta cuando lo hacia)
        estado=estado_ver.strip().lower() 
        if estado not in estados_validos:
            flash(f"El estado '{estado_ver}' no es válido. Opciones permitidas: activo, inactivo, todos.","warning",)
            return redirect(url_for('sector.index'))
    else:
        estado = 'activo' #por defecto activo

    if estado == 'todos': #Por defecto muestra los activos
        estado_bool = None
    elif estado == 'inactivo':
        estado_bool=False
    else:
        estado_bool = True

    #Filtro Nombre
    nombre= request.args.get('nombre', '').strip()
    #Filtro Jefe de Servicio
    jefe_id_ver = request.args.get('jefe_id', "").strip()
    jefe_id= None
    if jefe_id_ver:
        if not jefe_id_ver.isdigit():
            flash("El identificador del jefe debe ser numérico.", "warning")
            return redirect(url_for("sector.index"))
        jefe_id = int(jefe_id_ver)
    #verificacion de orden
    campos_orden_validos=['nombre','fechacreacion', 'sector_id']
    order_by_ver = request.args.get('order_by')
    if order_by_ver is not None:
        order_by = order_by_ver.strip().lower()
        if order_by not in campos_orden_validos:
            flash(f"El campo de ordenamiento '{order_by_ver}' no es válido. Opciones: nombre, fechacreacion, sector_id.","warning")
            return redirect(url_for('sector.index'))
    else:
        order_by = 'sector_id'

    dir_validas= ['asc', 'desc']
    order_dir_ver = request.args.get('order_dir')

    if order_dir_ver is not None:
        order_dir = order_dir_ver.strip().lower()
        if order_dir not in dir_validas:
            flash(f"La dirección de ordenamiento '{order_dir_ver}' no es válida. Opciones: asc, desc.","warning",)
            return redirect(url_for('sector.index'))
    else:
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
        return redirect(url_for('sector.index'))
    
    return render_template('sectors/index.html',sectores=result["sectores"],pagination=result,estado_actual=estado, has_permission=check_permission, 
                           nombre_actual=nombre,jefe_actual=jefe_id,jefes_filtro=todos_los_jefes,order_by=order_by, order_dir=order_dir,
                           per_page=per_page,query_args=query_args)

@sector_bp.route('/<int:sector_id>', methods=['GET'])
@permission_required('listar_sector_especifico')   
def get_sector(sector_id):
    """obtener un sector específico, se verifica que si es jefe de servicio solo pueda entrar al suyo
     se envia a service el id de sector, en caso de error se levanta una excepcion
    si devuelve un dto vacio se informa un 404 y si se pudo obtener el sector se informa el exito"""
    usuario_id = session.get('user_id')
    usuario = UserService.get_user_by_id(usuario_id)

    if usuario.role_name == "Jefe de Servicio":
        if usuario.sector_id != sector_id:
            error_payload = {"error": "Usted no es jefe de servicio de este sector", "status": 403}
            print(f"[API CONSOLE LOG] 403 Forbidden: {error_payload}")

            flash("Usted no es jefe de servicio de este sector", "warning")
            return redirect(url_for('home'))
    try:
        sector_dto = SectorService.get_sector_by_id(sector_id)
    except ValueError as err:
        error_payload = {"error": str(err), "status": 500}
        print(f"[API CONSOLE LOG] 500 Not Found: {error_payload}")

        flash(str(err), "warning")
        return redirect(url_for('sector.index'))
    
    if sector_dto is None:
        error_payload = {"error": "Sector no encontrado.", "status": 404}
        print(f"[API CONSOLE LOG] 404 Not Found: {error_payload}", flush=True)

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
    """se obtiene el personal activo (que trabaja actualmente en el hospital), se obtiene id del usuario conectado,
    se verifica si es jefe de servicio y si es del sector seleccionado, sino da error 403 y redirecciona al home
    se envia al service y si no existe el sector se informa un 404, sino se devuelve el sector con el personal"""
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
            error_payload = {"error": "Sector no encontrado.", "status": 404}
            print(f"[API CONSOLE LOG] 404 Not Found: {error_payload}", flush=True) #flush para que lo muestre en consola
            flash("El sector solicitado no existe.","warning")
            return redirect(url_for("sector.index"))
    except ValueError as err:
        error_payload = {"error": str(err), "status": 400}
        print(f"[API CONSOLE LOG] 400 Bad Request: {error_payload}")

        flash(str(err), "danger")
        return redirect(url_for("sector.index"))

    page = max(request.args.get('page', 1, type=int), 1)
    per_page = parse_page_size(request.args.get('per_page', 25))
    filters = {
        "sector": sector_id,
    }
    try:
        result = SectorService.get_sector_personnel(page=page, per_page=per_page, filters=filters)
        
        success_payload = {"message": "Personal del sector obtenido con éxito.", "status": 200, "sector_id": sector_id}
        print(f"[API CONSOLE LOG] 200 OK: {success_payload}")

    except ValueError as err:
        error_payload = {"error": str(err), "status": 400}
        print(f"[API CONSOLE LOG] 400 Bad Request: {error_payload}")

        flash(str(err), "warning")
        return redirect(url_for("sector.get_sector_personnel", sector_id=sector_id))
    
    return render_template('sectors/personal_sector.html',personal=result,per_page=per_page,sector_id=sector_id,query_args={"sector_id": sector_id})

@sector_bp.route('/<int:sector_id>/delete', methods=['POST','DELETE']) 
@permission_required('eliminar_sector')
def delete(sector_id):
    """controller para poder eliminar un sector, si no se encuentra el sector se devuelve un 404
    si se realiza la eliminacion se informa que se elimino correctamente, en caso de que no se pueda eliminar pero si desactivar
    porque tiene pedidos asociados se informa que se desactivo"""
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
            return redirect(url_for('sector.index'))
        elif resultado.get("accion") == "desactivado":
            success_payload = {"message": "El sector ha sido desactivado.", "status": 200, "result": resultado}
            print(f"[API CONSOLE LOG] 200 OK: {success_payload}")

            flash(" El sector ha sido desactivado. Porque tiene pedidos asociados")
            return redirect(url_for('sector.get_sector', sector_id=sector_id))
    except ValueError as err:
        error_payload = {"error": str(err), "status": 400}
        print(f"[API CONSOLE LOG] 400 Bad Request: {error_payload}")

        flash(str(err), "danger")
        return redirect(url_for('sector.get_sector', sector_id=sector_id))
    except Exception as err:
        # Atrapa cualquier otro error no previsto
        flash("Ocurrió un error inesperado al procesar la solicitud.", "danger")
        return redirect(url_for('sector.index'))