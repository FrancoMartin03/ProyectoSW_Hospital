from sqlalchemy import select, func
from src.core.database import db
from src.core.modelos.cuotas.cuota import Cuota
from src.core.modelos.sectores.sector import Sector
from src.core.enums.tipoComida_enum import TipoComida


class QuotaService:

    @staticmethod
    def get_paginated_quotas(page=1, per_page=25, filters=None):
        """Lista los cupos con filtros por sector y tipo de comida, ordenados por sector."""



    @staticmethod
    def get_quota_by_id(quota_id):
        """Devuelve un cupo por su id, o None si no existe."""
        return db.session.get(Cuota, quota_id)

    @staticmethod
    def create_quota(data):
        """Crea un cupo validando sector activo, tipo de comida, cantidad y que no se repita."""
        sector_id = data.get('sector_id')
        tipo_comida = data.get('tipo_comida')
        cantidad = data.get('cantidad')

        if not isinstance(cantidad, int) or cantidad <= 0:
            raise ValueError("La cantidad debe ser un número mayor a 0")

        if tipo_comida not in [t.value for t in TipoComida]:
            raise ValueError("Tipo de comida no válido")

        sector = db.session.get(Sector, sector_id)
        if sector is None or not sector.activo:
            raise ValueError("El sector no existe o está inactivo")

        existente = db.session.scalar(
            select(Cuota).where(
                Cuota.sector_id == sector_id,
                Cuota.tipoComida == tipo_comida
            )
        )
        if existente is not None:
            raise ValueError("Ya existe un cupo para este sector y tipo de comida")

        cuota = Cuota(sector_id=sector_id, tipoComida=tipo_comida, cupo_maximo=cantidad)
        db.session.add(cuota)
        db.session.commit()
        return cuota
    
    @staticmethod
    def update_quota(quota_id, data):
        """Modifica un cupo con las mismas validaciones que el alta."""
        cuota = QuotaService.get_quota_by_id(quota_id)
        sector_id = data.get('sector_id')
        tipo_comida = data.get('tipo_comida')
        cantidad = data.get('cantidad')
        
        if cuota is None:
            raise ValueError("El cupo no existe")

        if not isinstance(cantidad, int) or cantidad <= 0:
            raise ValueError("La cantidad debe ser un número mayor a 0")

        if tipo_comida not in [t.value for t in TipoComida]:
            raise ValueError("Tipo de comida no válido")

        sector = db.session.get(Sector, sector_id)
        if sector is None or not sector.activo:
            raise ValueError("El sector no existe o está inactivo")
        
        existente = db.session.scalar(
            select(Cuota).where(
                Cuota.sector_id == sector_id,
                Cuota.tipoComida == tipo_comida,
                Cuota.cuota_id != cuota.cuota_id
            )
        )
        if existente is not None:
            raise ValueError("Ya existe un cupo para este sector y tipo de comida")

        cuota.sector_id = sector_id
        cuota.tipoComida = tipo_comida
        cuota.cupo_maximo = cantidad
        
        db.session.commit()
        return cuota
