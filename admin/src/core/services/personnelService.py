from src.core.database import db
from src.core.modelos.personas.persona import Persona
from src.core.modelos.personas.tipoPersona import TipoPersona
from src.core.modelos.sectores.sector import Sector
from src.core.modelos.solicitudes.tipoMenu import TipoMenu
from src.core.modelos.historiales.historialSector import HistorialSector
from datetime import datetime
from sqlalchemy import select, func, or_
import math
import re
import csv
import io

class PersonnelService:

    @staticmethod
    def get_paginated_personnel(page=1, per_page=25, filters=None, user_role=None, user_sector_id=None):
        """Lista el personal aplicando paginación, filtros y reglas de rol (Jefe de Servicio / Alimentación / Comedor)."""
        query = select(Persona)

        if filters is None:
            filters = {}

        # Filtro de estado por defecto (activos)
        if 'activo' not in filters or filters['activo'] is None:
            filters['activo'] = True

        if filters.get('activo') is not None:
            query = query.where(Persona.activo == filters['activo'])

        if filters.get('dni'):
            query = query.where(Persona.dni.ilike(f"%{filters['dni']}%"))

        if filters.get('nombre'):
            term = f"%{filters['nombre']}%"
            query = query.where(
                or_(
                    Persona.nombreCompleto.ilike(term)
                )
            )

        if filters.get('tipo_id'):
            query = query.where(Persona.tipo_id == filters['tipo_id'])

        if filters.get('tipo_menu_id'):
            query = query.where(Persona.tipoMenu_id == filters['tipo_menu_id'])

        # Reglas de negocio segun el rol del usuario 
        if user_role == 'Jefe de Servicio':
            # El Jefe de Servicio ve el personal de su propio sector y los Residentes de cualquier sector
            tipo_residente = db.session.scalar(select(TipoPersona).filter(TipoPersona.TipoPersona.ilike('%Residente%')))
            residente_id = tipo_residente.tipo_persona_id if tipo_residente else None

            if residente_id:
                query = query.where(
                    or_(
                        Persona.sector_id == user_sector_id,
                        Persona.tipo_id == residente_id
                    )
                )
            else:
                query = query.where(Persona.sector_id == user_sector_id)
            
            # Si el Jefe de Servicio filtra por un sector específico, respetamos su sector asignado o filtramos si coincide
            if filters.get('sector_id'):
                if int(filters['sector_id']) == int(user_sector_id):
                    query = query.where(Persona.sector_id == user_sector_id)
                else:
                    query = query.where(Persona.sector_id == -1) 
        else:
            # Administrador / Servicio de Alimentación / Comedor pueden filtrar por cualquier sector libremente
            if filters.get('sector_id'):
                query = query.where(Persona.sector_id == filters['sector_id'])

        # Ordenamiento
        sort_by = filters.get('sort_by', 'nombreCompleto')
        direction = filters.get('direction', 'asc')

        order_col = Persona.nombreCompleto if sort_by == 'nombre' else Persona.dni if sort_by == 'dni' else Persona.fechaCreacion

        if direction == 'desc':
            query = query.order_by(order_col.desc())
        else:
            query = query.order_by(order_col.asc())

        total = db.session.scalar(select(func.count()).select_from(query.subquery())) or 0
        offset_val = (page - 1) * per_page
        
        items = db.session.scalars(query.offset(offset_val).limit(per_page)).all()
        total_pages = math.ceil(total / per_page) if per_page > 0 else 1

        return {
            "total": total,
            "pages": total_pages,
            "current_page": page,
            "personnel": items
        }

    @staticmethod
    def get_person_by_dni(dni: str):
        """Obtiene una persona por su DNI (Clave Primaria)."""
        return db.session.get(Persona, dni)

    @staticmethod
    def create_person(data: dict, user_role=None, user_sector_id=None):
        """Crea un nuevo registro de personal validando reglas de negocio y tipos."""
        dni = str(data.get('dni', '')).strip()
        nombre_completo = str(data.get('nombreCompleto', '')).strip()
        tipo_id = data.get('tipo_id')
        tipo_menu_id = data.get('tipoMenu_id') or data.get('tipo_menu_id')
        sector_id = data.get('sector_id')

        dni_str = str(dni).strip()
        if not dni_str.isdigit():
            raise ValueError("El DNI ingresado debe contener únicamente números.")

        if not dni or not nombre_completo:
            raise ValueError("El DNI y el nombre completo son obligatorios.")
        
        dni_limpio = re.sub(r'\D', '', dni)
        if not (7 <= len(dni_limpio) <= 8):
            raise ValueError("El DNI debe contener entre 7 y 8 dígitos.")

        # Verifica que el DNI sea unico
        if db.session.get(Persona, dni_limpio):
            raise ValueError("Ya existe una persona registrada con el DNI ingresado.")

        if not tipo_id:
            raise ValueError("El tipo de personal es obligatorio.")
        
        tipo_persona_obj = db.session.get(TipoPersona, tipo_id)
        if not tipo_persona_obj:
            raise ValueError("El tipo de personal especificado no existe.")

        if not tipo_menu_id:
            raise ValueError("El tipo de menú predeterminado es obligatorio.")
        
        if not db.session.get(TipoMenu, tipo_menu_id):
            raise ValueError("El tipo de menú seleccionado no existe.")

        is_residente = "residente" in tipo_persona_obj.TipoPersona.lower()

        # Reglas por Rol
        if user_role == 'Jefe de Servicio':
            if is_residente:
                raise ValueError("Los Jefes de Servicio no pueden registrar personal de tipo Residente.")
            sector_id = user_sector_id
            if not sector_id:
                raise ValueError("El usuario no tiene un sector asignado para registrar personal.")
        else:
            if is_residente:
                sector_id = None  
            else:
                if not sector_id:
                    raise ValueError("El personal fijo requiere un sector asignado.")
                if not db.session.get(Sector, sector_id):
                    raise ValueError("El sector seleccionado no existe.")
        nuevo_sector_id = int(sector_id) if sector_id else None

        new_person = Persona(
            dni=dni_limpio,
            nombreCompleto=nombre_completo,
            tipo_id=int(tipo_id),
            tipoMenu_id=int(tipo_menu_id), 
            sector_id=nuevo_sector_id,
            activo=True
        )

        db.session.add(new_person)
        if nuevo_sector_id is not None:
            new_person.historial_sectores.append(
                HistorialSector(
                    sector_id=nuevo_sector_id,
                    fecha_desde=datetime.now(),
                    fecha_hasta=None
                )
            )
        db.session.commit()
        return new_person

    @staticmethod
    def update_person(dni: str, data: dict, user_role=None, user_sector_id=None):
        """Actualiza los datos de una persona aplicando validaciones de rol y sector."""
        person = db.session.get(Persona, dni)
        if not person:
            raise ValueError("La persona que intenta modificar no existe.")
        sector_anterior = person.sector_id # esto lo guardo para comparar al momento de actualizar el historial

        # Validar permisos si es Jefe de Servicio
        if user_role == 'Jefe de Servicio':
            tipo_obj = db.session.get(TipoPersona, person.tipo_id)
            if tipo_obj and "residente" in tipo_obj.TipoPersona.lower():
                raise ValueError("No cuenta con permisos para modificar personal de tipo Residente.")
            if person.sector_id != user_sector_id:
                raise ValueError("No puede modificar personal perteneciente a otro sector.")

        nuevo_nombre = data.get('nombreCompleto')
        if nuevo_nombre:
            person.nombreCompleto = str(nuevo_nombre).strip()

        nuevo_tipo_id = data.get('tipo_id')
        if nuevo_tipo_id:
            tipo_obj = db.session.get(TipoPersona, nuevo_tipo_id)
            if not tipo_obj:
                raise ValueError("El tipo de personal especificado no existe.")
            
            is_residente = "residente" in tipo_obj.TipoPersona.lower()
            person.tipo_id = int(nuevo_tipo_id)

            if is_residente:
                person.sector_id = None  
            else:
                nuevo_sector = data.get('sector_id')
                if user_role == 'Jefe de Servicio':
                    person.sector_id = user_sector_id
                elif nuevo_sector:
                    if not db.session.get(Sector, nuevo_sector):
                        raise ValueError("El sector indicado no existe.")
                    person.sector_id = int(nuevo_sector)

        nuevo_menu_id = data.get('tipoMenu_id') or data.get('tipo_menu_id')
        if nuevo_menu_id:
            if not db.session.get(TipoMenu, nuevo_menu_id):
                raise ValueError("El tipo de menú especificado no existe.")
            person.tipoMenu_id = int(nuevo_menu_id) 

        if data.get('activo') is not None:
            person.activo = bool(data.get('activo'))

        # Actualizar historial de sectores si hubo un cambio
        if person.sector_id != sector_anterior:
            ahora = datetime.now()
            
            # Buscamos el historial activo actual para cerrarlo
            historial_activo = db.session.execute(
                select(HistorialSector).where(
                    HistorialSector.persona_dni == person.dni,
                    HistorialSector.fecha_hasta.is_(None)
                )
            ).scalars().first()

            if historial_activo:
                historial_activo.fecha_hasta = ahora
                
            # Si se le asigna un nuevo sector, creamos el registro en el historial
            if person.sector_id is not None:
                db.session.add(
                    HistorialSector(
                        persona_dni=person.dni,
                        sector_id=person.sector_id,
                        fecha_desde=ahora,
                        fecha_hasta=None
                    )
                )

        db.session.commit()
        return person

    @staticmethod
    def get_all_personnel_types():
        """Obtiene todos los tipos de personal predefinidos."""
        return db.session.scalars(select(TipoPersona)).all()

    @staticmethod
    def get_all_menu_types():
        """Obtiene todos los tipos de menú disponibles."""
        return db.session.scalars(select(TipoMenu)).all()

    @staticmethod
    def get_all_sectors():
        """Obtiene todos los sectores disponibles en el sistema."""
        return db.session.scalars(select(Sector)).all()
    
    @staticmethod
    def delete_or_deactivate_person(dni: str, user_role=None, user_sector_id=None):
        """Elimina físicamente si no tiene registros históricos, o realiza baja lógica (activo = False) en caso contrario."""
        person = db.session.get(Persona, dni)
        if not person:
            raise ValueError("La persona no existe.")

        if user_role == 'Jefe de Servicio':
            if person.sector_id != user_sector_id:
                raise ValueError("No puede operar sobre personal de otro sector.")
            tipo_obj = db.session.get(TipoPersona, person.tipo_id)
            if tipo_obj and "residente" in tipo_obj.TipoPersona.lower():
                raise ValueError("No puede modificar ni eliminar personal residente.")

        try:
            has_relations = len(person.solicitudes) > 0 or len(person.entregas) > 0
            
            if has_relations:
                person.activo = False
                db.session.commit()
                return {"status": "deactivated", "message": "La persona tiene registros históricos asociados; se ha aplicado desactivación lógica."}
            else:
                db.session.delete(person)
                db.session.commit()
                return {"status": "deleted", "message": "Persona eliminada definitivamente con éxito."}
        except Exception:
            db.session.rollback()
            person.activo = False
            db.session.commit()
            return {"status": "deactivated", "message": "Se produjo un error al verificar dependencias; se ha desactivado lógicamente."}


    @staticmethod
    def preview_csv_import(file_storage):
        """Analiza el archivo CSV subido resolviendo nombres de tipo, menú y sector a sus IDs correspondientes."""

        resultados = {
            "nuevos": [],
            "existentes": [],
            "errores": []
        }

        try:
            stream = io.TextIOWrapper(file_storage.stream, encoding='utf-8-sig') # utf-8-sig maneja posibles BOM de Excel
            reader = csv.DictReader(stream)
            
            # Normalizar nombres de columnas del CSV (quitando espacios y pasando a minúsculas)
            if not reader.fieldnames:
                raise ValueError("El archivo CSV está vacío o no tiene cabeceras.")

            # Creamos un diccionario de mapeo flexible
            fieldnames_raw = [fn.strip() for fn in reader.fieldnames]
            fieldnames_lower = {re.sub(r'[^a-z0-9]', '', fn.lower()): fn for fn in fieldnames_raw}
            
            # Búsqueda flexible de columnas con múltiples alias
            col_dni = next((fieldnames_lower[k] for k in fieldnames_lower if 'dni' in k), None)
            col_nombre = next((fieldnames_lower[k] for k in fieldnames_lower if 'nombre' in k or 'apellido' in k), None)
            col_tipo = next((fieldnames_lower[k] for k in fieldnames_lower if 'tipopersonal' in k or (('tipo' in k) and ('personal' in k or 'empleado' in k or 'trabajador' in k))), None)
            if not col_tipo: # Si no encuentra compuesto, busca uno que solo tenga 'tipo'
                col_tipo = next((fieldnames_lower[k] for k in fieldnames_lower if 'tipo' in k), None)

            col_menu = next((fieldnames_lower[k] for k in fieldnames_lower if 'menu' in k), None)
            col_sector = next((fieldnames_lower[k] for k in fieldnames_lower if 'sector' in k or 'area' in k or 'departamento' in k), None)

            if not all([col_dni, col_nombre, col_tipo, col_menu]):
                raise ValueError(f"No se pudieron detectar las columnas obligatorias. Columnas detectadas en el CSV: {fieldnames_raw}. Se requiere DNI, Nombre, Tipo de Personal y Tipo de Menú.")

            tipos_personal_db = db.session.scalars(select(TipoPersona)).all()
            tipos_menu_db = db.session.scalars(select(TipoMenu)).all()
            sectores_db = db.session.scalars(select(Sector)).all()

            mapa_tipos = {re.sub(r'[^a-z0-9]', '', t.TipoPersona.strip().lower()): t.tipo_persona_id for t in tipos_personal_db}
            mapa_menus = {re.sub(r'[^a-z0-9]', '', m.nombre.strip().lower()): m.tipo_menu_id for m in tipos_menu_db}
            mapa_sectores = {re.sub(r'[^a-z0-9]', '', s.nombre.strip().lower()): s.sector_id for s in sectores_db}

            for index, row in enumerate(reader, start=2):
                dni = str(row.get(col_dni, '')).strip()
                nombre = str(row.get(col_nombre, '')).strip()
                str_tipo = str(row.get(col_tipo, '')).strip()
                str_menu = str(row.get(col_menu, '')).strip()
                str_sector = str(row.get(col_sector, '')).strip() if col_sector else ''

                dni_limpio = re.sub(r'\D', '', dni)

                if not dni_limpio or not nombre or not str_tipo or not str_menu:
                    resultados["errores"].append({
                        "fila": index,
                        "dni": dni or "Vacío",
                        "nombre": nombre or "Sin nombre",
                        "motivo": "Faltan campos obligatorios (DNI, Nombre Completo, Tipo Personal, Tipo Menú)."
                    })
                    continue

                if not (7 <= len(dni_limpio) <= 8):
                    resultados["errores"].append({
                        "fila": index,
                        "dni": dni,
                        "nombre": nombre,
                        "motivo": "El DNI debe tener entre 7 y 8 dígitos numéricos."
                    })
                    continue

                # Normalizar clave ingresada para comparar contra la BD
                key_tipo = re.sub(r'[^a-z0-9]', '', str_tipo.lower())
                key_menu = re.sub(r'[^a-z0-9]', '', str_menu.lower())

                # Resolver Tipo de Persona
                tipo_id = mapa_tipos.get(key_tipo)
                if not tipo_id:
                    resultados["errores"].append({
                        "fila": index,
                        "dni": dni,
                        "nombre": nombre,
                        "motivo": f"El tipo de personal '{str_tipo}' no existe en el sistema."
                    })
                    continue

                # Resolver Tipo de Menú
                tipo_menu_id = mapa_menus.get(key_menu)
                if not tipo_menu_id:
                    resultados["errores"].append({
                        "fila": index,
                        "dni": dni,
                        "nombre": nombre,
                        "motivo": f"El tipo de menú '{str_menu}' no existe en el sistema."
                    })
                    continue

                # Resolver Sector
                sector_id = None
                tipo_obj = db.session.get(TipoPersona, tipo_id)
                is_residente = tipo_obj and "residente" in tipo_obj.TipoPersona.lower()

                if str_sector:
                    key_sector = re.sub(r'[^a-z0-9]', '', str_sector.lower())
                    sector_id = mapa_sectores.get(key_sector)
                    if not sector_id and not is_residente:
                        resultados["errores"].append({
                            "fila": index,
                            "dni": dni,
                            "nombre": nombre,
                            "motivo": f"El sector '{str_sector}' no existe en el sistema."
                        })
                        continue

                if not is_residente and not sector_id:
                    resultados["errores"].append({
                        "fila": index,
                        "dni": dni,
                        "nombre": nombre,
                        "motivo": "El personal no residente requiere un sector válido."
                    })
                    continue

                if is_residente:
                    sector_id = None

                persona_existente = db.session.get(Persona, dni_limpio)
                
                item_data = {
                    "dni": dni_limpio,
                    "nombreCompleto": nombre,
                    "tipo_id": tipo_id,
                    "tipoMenu_id": tipo_menu_id,
                    "sector_id": sector_id,
                    "nombre_tipo": str_tipo,
                    "nombre_menu": str_menu,
                    "nombre_sector": str_sector if not is_residente and str_sector else "Sin sector (Residente)"
                }

                if persona_existente:
                    resultados["existentes"].append(item_data)
                else:
                    resultados["nuevos"].append(item_data)

        except Exception as e:
            raise ValueError(f"Error al procesar el archivo CSV: {str(e)}")

        return resultados

    @staticmethod
    def process_confirm_import(seleccionados: list, user_role=None, user_sector_id=None):
        """Procesa e inserta únicamente los registros seleccionados por el usuario."""
        importados_cant = 0
        for item in seleccionados:
            try:
                # Reutiliza el metodo de crear persona
                PersonnelService.create_person(item, user_role=user_role, user_sector_id=user_sector_id)
                importados_cant += 1
            except Exception:
                # Si falla alguno individualmente, se omite
                continue
        return importados_cant