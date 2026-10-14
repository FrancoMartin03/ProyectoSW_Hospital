from flask import Blueprint, render_template, request,jsonify, abort, session, redirect, flash, url_for
from src.web.handlers.permisos import permission_required
from src.core.services.sectorService import SectorService
from src.core.services.userService import UserService
from datetime import date

sector_bp = Blueprint('sector', __name__, url_prefix='/api/sectors')

@sector_bp.route('/', methods=['GET'])
@permission_required('listar_sectores') 
def index():
    """obtener el listado de sectores"""
    estado =request.args.get('estado', 'activo').strip().lower()  # Por defecto muestra los activos
    if estado == 'todos': #Por defecto muestra los activos
        estado_bool = None
    #elif estado == 'inactivo':
     #   estado_bool=False
    else:
        estado_bool = True
    page = max(request.args.get('page',1, type=int), 1)
    per_page=25
    filters = {
        "estado": estado_bool
    }
    try:
        result = SectorService.get_sectors(page=page, per_page=per_page,filters=filters)
    except Exception as err:
        flash(str(err), 'danger')
        return redirect(url_for('home'))
    return render_template('sectors/index.html',sectores=result["sectores"],pagination=result,estado_actual=estado)

@sector_bp.route('/<int:sector_id>', methods=['GET'])
@permission_required('listar_sectores')   
def get_sector(sector_id):
    """obtener un sector específico"""
    try:
        sector_dto= SectorService.get_sector_by_id(sector_id)
    except ValueError as err:
        flash(str(err), "warning")
        return redirect(url_for('sector.index'))
    
    if sector_dto is None:
        flash("Sector no encontrado", "warning")
        return redirect(url_for('sector.index'))
        #return jsonify({"error": "Sector no encontrado."}), 404
         
    return render_template('sectors/sector_detallado.html', sector=sector_dto)

@sector_bp.route('/<int:sector_id>/personnel', methods=['GET'])
@permission_required('ver_personal_sector')
def get_sector_personnel(sector_id):
    usuario_id = session.get('user_id')
    usuario=UserService.get_user_by_id(usuario_id)

    if usuario.role_name == "Jefe de Servicio":
        if usuario.sector_id != sector_id:
            flash("Usted no es jefe de servicio de este sector", "warning")
            return redirect(url_for('home'))
            #return jsonify({"error": "Usted no es jefe de servicio de este sector"}), 403
    try:
        if SectorService.get_sector_by_id(sector_id) == None:
            flash("El sector solicitado no existe.","warning")
            return redirect(url_for("home"))
    except ValueError as err:
        flash(str(err), "danger")
        return redirect(url_for("home"))
    
    fecha=request.args.get('fecha')
    if fecha == None:
        fecha=date.today().strftime("%Y-%m-%d")

    page = max(request.args.get('page',1, type=int), 1)
    per_page=25
    filters={
        "sector":sector_id,
        "fecha": fecha
    }
    try:
        result = SectorService.get_sector_personnel(page=page, per_page=per_page, filters=filters)
    except ValueError as err:
        flash(str(err), "warning")
        return redirect(url_for('home'))
        #return jsonify({"error":str(error)}), 400
    return render_template('sectors/personal_sector.html',personal=result)