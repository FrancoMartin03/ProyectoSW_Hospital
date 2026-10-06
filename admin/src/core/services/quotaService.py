from sqlalchemy import select, func
from src.core.database import db
from src.core.modelos.cuotas.cuota import Cuota
from src.core.modelos.sectores.sector import Sector
from src.core.enums.tipoComida_enum import TipoComida
from src.core.DTOs.quota_dto import QuotaDTO
from src.core.exceptions import ForbiddenSectorError

class QuotaService:

    @staticmethod
    def get_paginated_quotas(page=1, per_page=25, filters=None, sector_usuario=None):
        """Lista los cupos con filtros por sector y tipo de comida, ordenados por sector."""
        if filters is None:
            filters = {}

        
        #1. Consulta por todos los cupos.
        consulta = select(Cuota)    

        sector = filters.get('sector_id')
       
        #1.1. Valida que el sector del usuario sea el mismo que el filtro.
        if sector_usuario is not None:
            if sector and sector_usuario != sector:
                raise ForbiddenSectorError(sector)
            sector = sector_usuario
        
        #2. Filtra por sector si es que hay filtro.   
        if sector:
            consulta = consulta.where(Cuota.sector_id == sector)

        #3. Filtra por tipo de comida si es que hay filtro.
        tipo_comida = filters.get('tipo_comida')
        if tipo_comida:
            if tipo_comida not in [t.value for t in TipoComida]:
                raise ValueError("Tipo de comida no válido")
            consulta = consulta.where(Cuota.tipoComida == tipo_comida)

        #4. Ordena por sector.
        consulta = consulta.order_by(Cuota.sector_id)

        #5. Cuenta el total de cupos para hacer la paginación.
        total = db.session.scalar(select(func.count()).select_from(consulta.subquery()))

        #6. Limita la consulta a la pagina y cantidad de elementos por pagina.
        consulta = consulta.limit(per_page).offset((page - 1) * per_page)

        #7. Ejecuta la consulta y devuelve los resultados.
        cuotas = db.session.scalars(consulta).all()
        
        return [QuotaDTO.from_entity(c) for c in cuotas], total



    @staticmethod
    def get_quota_by_id(quota_id, sector_usuario=None):
        """Devuelve un cupo por su id, None si no existe, ForbiddenSectorError si el cupo es de otro sector."""
        cuota = db.session.get(Cuota, quota_id)
       
        if cuota is None:
            return None
        
        if sector_usuario is not None and cuota.sector_id != sector_usuario:
            raise ForbiddenSectorError(cuota.sector_id)
        
        return QuotaDTO.from_entity(cuota)

    @staticmethod
    def create_quota(data):
        """Crea un cupo validando sector activo, tipo de comida, cantidad y que no se repita."""
        # 1. saca los datos del JSON que mandó el cliente
        sector_id = data.get('sector_id')
        tipo_comida = data.get('tipo_comida')
        cantidad = data.get('cantidad')
        
        # 2. valida que la cantidad sea un entero mayor a 0
        if not isinstance(cantidad, int) or cantidad <= 0:
            raise ValueError("La cantidad debe ser un número mayor a 0")

        # 3. valida que el tipo de comida sea una de las opciones del enum
        if tipo_comida not in [t.value for t in TipoComida]:
            raise ValueError("Tipo de comida no válido")

        # 4. valida que el sector exista y esté activo
        sector = db.session.get(Sector, sector_id)
        if sector is None or not sector.activo:
            raise ValueError("El sector no existe o está inactivo")

        # 5. valida que no haya otro cupo con el mismo sector y tipo de comida
        existente = db.session.scalar(
            select(Cuota).where(
                Cuota.sector_id == sector_id,
                Cuota.tipoComida == tipo_comida
            )
        )
        if existente is not None:
            raise ValueError("Ya existe un cupo para este sector y tipo de comida")

        # 6. crea el cupo y lo guarda en la base
        cuota = Cuota(sector_id=sector_id, tipoComida=tipo_comida, cupo_maximo=cantidad)
        db.session.add(cuota)
        db.session.commit()
        return QuotaDTO.from_entity(cuota)
    
    @staticmethod
    def update_quota(quota_id, data):
        """Modifica un cupo con las mismas validaciones que el alta."""
        # 1. saca los datos del JSON que mandó el cliente
        cuota = db.session.get(Cuota, quota_id)
        sector_id = data.get('sector_id')
        tipo_comida = data.get('tipo_comida')
        cantidad = data.get('cantidad')
        
        # 2. valida que el cupo exista
        if cuota is None:
            raise ValueError("El cupo no existe")

        # 3. valida que la cantidad sea un entero mayor a 0
        if not isinstance(cantidad, int) or cantidad <= 0:
            raise ValueError("La cantidad debe ser un número mayor a 0")

        # 4. valida que el tipo de comida sea una de las opciones del enum
        if tipo_comida not in [t.value for t in TipoComida]:
            raise ValueError("Tipo de comida no válido")

        # 5. valida que el sector exista y esté activo
        sector = db.session.get(Sector, sector_id)
        if sector is None or not sector.activo:
            raise ValueError("El sector no existe o está inactivo")
        
        # 6. valida que no haya otro cupo con el mismo sector y tipo de comida
        existente = db.session.scalar(
            select(Cuota).where(
                Cuota.sector_id == sector_id,
                Cuota.tipoComida == tipo_comida,
                Cuota.cuota_id != cuota.cuota_id
            )
        )
        if existente is not None:
            raise ValueError("Ya existe un cupo para este sector y tipo de comida")

        # 7. actualiza el cupo y lo guarda en la base
        cuota.sector_id = sector_id
        cuota.tipoComida = tipo_comida
        cuota.cupo_maximo = cantidad
        
        db.session.commit()
        return QuotaDTO.from_entity(cuota)

