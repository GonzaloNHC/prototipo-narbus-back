from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func, extract, desc, text, cast, String
from app.modules.peajes.models.peajes_models import PeajeRegistro, PeajeRegistro2, Peaje, TSC, RazonSocial
from app.modules.viajes.models.entidades_model import BusesModel

EXCLUDED_PEAJE = "Sitio Web (nombre_peaje)"
EXCLUDED_BUS = "1018"

class PeajesRepository:
    @staticmethod
    def get_peajes(db: Session, skip: int = 0, limit: int = 100):
        return db.query(Peaje).filter(Peaje.nombre_peaje != EXCLUDED_PEAJE).offset(skip).limit(limit).all()

    @staticmethod
    def get_registros(db: Session, skip: int = 0, limit: int = 100):
        return db.query(PeajeRegistro)\
            .join(Peaje, PeajeRegistro.id_peaje == Peaje.id)\
            .join(TSC, PeajeRegistro.tsc_info)\
            .join(BusesModel, TSC.id_bus == BusesModel.id)\
            .filter(Peaje.nombre_peaje != EXCLUDED_PEAJE)\
            .filter(BusesModel.n_bus != EXCLUDED_BUS)\
            .options(joinedload(PeajeRegistro.peaje_info), joinedload(PeajeRegistro.tsc_info))\
            .offset(skip).limit(limit).all()

    @staticmethod
    def get_registros2(db: Session, skip: int = 0, limit: int = 100):
        return db.query(PeajeRegistro2)\
            .join(Peaje, PeajeRegistro2.id_peaje == Peaje.id)\
            .join(BusesModel, PeajeRegistro2.id_bus == BusesModel.id)\
            .filter(Peaje.nombre_peaje != EXCLUDED_PEAJE)\
            .filter(BusesModel.n_bus != EXCLUDED_BUS)\
            .options(joinedload(PeajeRegistro2.peaje_info), joinedload(PeajeRegistro2.tsc_info))\
            .offset(skip).limit(limit).all()

    @staticmethod
    def get_tsc(db: Session, skip: int = 0, limit: int = 100):
        return db.query(TSC).offset(skip).limit(limit).all()

    @staticmethod
    def get_tsc_by_id(db: Session, id_tarjeta: int):
        return db.query(TSC).filter(TSC.id_tarjeta == id_tarjeta).first()

    @staticmethod
    def get_empresas(db: Session, anio: int = None, mes: int = None):
        if anio is None:
            from datetime import datetime
            anio = datetime.now().year

        filters_r1 = [
            Peaje.nombre_peaje != EXCLUDED_PEAJE,
            BusesModel.n_bus != EXCLUDED_BUS,
            extract('year', PeajeRegistro.fecha) == anio
        ]
        filters_r2 = [
            Peaje.nombre_peaje != EXCLUDED_PEAJE,
            BusesModel.n_bus != EXCLUDED_BUS,
            extract('year', PeajeRegistro2.fecha) == anio
        ]

        if mes:
            filters_r1.append(extract('month', PeajeRegistro.fecha) == mes)
            filters_r2.append(extract('month', PeajeRegistro2.fecha) == mes)

        empresas_r1 = db.query(RazonSocial.id, RazonSocial.empresa, RazonSocial.rut)\
            .join(TSC, TSC.empresa == RazonSocial.id)\
            .join(PeajeRegistro, PeajeRegistro.tsc == cast(TSC.id_tarjeta, String))\
            .join(Peaje, PeajeRegistro.id_peaje == Peaje.id)\
            .join(BusesModel, TSC.id_bus == BusesModel.id)\
            .filter(*filters_r1)\
            .group_by(RazonSocial.id, RazonSocial.empresa, RazonSocial.rut)\
            .all()

        empresas_r2 = db.query(RazonSocial.id, RazonSocial.empresa, RazonSocial.rut)\
            .join(PeajeRegistro2, PeajeRegistro2.empresa == RazonSocial.id)\
            .join(Peaje, PeajeRegistro2.id_peaje == Peaje.id)\
            .join(BusesModel, PeajeRegistro2.id_bus == BusesModel.id)\
            .filter(*filters_r2)\
            .group_by(RazonSocial.id, RazonSocial.empresa, RazonSocial.rut)\
            .all()

        empresas_map = {
            empresa_id: {"id": empresa_id, "nombre": nombre, "rut": rut}
            for empresa_id, nombre, rut in empresas_r1 + empresas_r2
            if empresa_id and nombre
        }

        return sorted(empresas_map.values(), key=lambda empresa: empresa["nombre"])

    @staticmethod
    def get_stats(db: Session, anio: int = None, mes: int = None, empresa_id: int = None):
        try:
            if anio is None:
                from datetime import datetime
                anio = datetime.now().year

            # Filtros base para R1
            filters_r1 = [
                Peaje.nombre_peaje != EXCLUDED_PEAJE,
                BusesModel.n_bus != EXCLUDED_BUS,
                extract('year', PeajeRegistro.fecha) == anio
            ]
            # Filtros base para R2
            filters_r2 = [
                Peaje.nombre_peaje != EXCLUDED_PEAJE,
                BusesModel.n_bus != EXCLUDED_BUS,
                extract('year', PeajeRegistro2.fecha) == anio
            ]
            
            if mes:
                filters_r1.append(extract('month', PeajeRegistro.fecha) == mes)
                filters_r2.append(extract('month', PeajeRegistro2.fecha) == mes)
            if empresa_id:
                filters_r1.append(TSC.empresa == empresa_id)
                filters_r2.append(PeajeRegistro2.empresa == empresa_id)

            # 1. Totales
            t1 = db.query(func.sum(PeajeRegistro.monto_total))\
                .join(Peaje, PeajeRegistro.id_peaje == Peaje.id)\
                .join(TSC, PeajeRegistro.tsc_info)\
                .join(BusesModel, TSC.id_bus == BusesModel.id)\
                .filter(*filters_r1).scalar() or 0

            t2 = db.query(func.sum(PeajeRegistro2.monto))\
                .join(Peaje, PeajeRegistro2.id_peaje == Peaje.id)\
                .join(BusesModel, PeajeRegistro2.id_bus == BusesModel.id)\
                .filter(*filters_r2).scalar() or 0
            
            total_gastos = float(t1) + float(t2)

            # 2. Por Mes
            m_expr1 = extract('month', PeajeRegistro.fecha).label('mes')
            a_expr1 = extract('year', PeajeRegistro.fecha).label('anio')
            res_m1 = db.query(m_expr1, a_expr1, func.sum(PeajeRegistro.monto_total))\
                .join(Peaje, PeajeRegistro.id_peaje == Peaje.id)\
                .join(TSC, PeajeRegistro.tsc_info)\
                .join(BusesModel, TSC.id_bus == BusesModel.id)\
                .filter(*filters_r1).group_by(m_expr1, a_expr1).all()

            m_expr2 = extract('month', PeajeRegistro2.fecha).label('mes')
            a_expr2 = extract('year', PeajeRegistro2.fecha).label('anio')
            res_m2 = db.query(m_expr2, a_expr2, func.sum(PeajeRegistro2.monto))\
                .join(Peaje, PeajeRegistro2.id_peaje == Peaje.id)\
                .join(BusesModel, PeajeRegistro2.id_bus == BusesModel.id)\
                .filter(*filters_r2).group_by(m_expr2, a_expr2).all()

            meses_map = {}
            for r in res_m1 + res_m2:
                k = (int(r[0] or 0), int(r[1] or 0))
                if k[0] > 0: meses_map[k] = meses_map.get(k, 0) + float(r[2] or 0)
            
            gasto_por_mes = [{"mes": k[0], "anio": k[1], "monto": v} for k, v in meses_map.items()]
            gasto_por_mes.sort(key=lambda x: (x['anio'], x['mes']))

            # 3. Por Empresa
            e_r1 = db.query(RazonSocial.empresa, func.sum(PeajeRegistro.monto_total))\
                .join(Peaje, PeajeRegistro.id_peaje == Peaje.id)\
                .join(TSC, PeajeRegistro.tsc_info)\
                .join(BusesModel, TSC.id_bus == BusesModel.id)\
                .join(RazonSocial, TSC.empresa == RazonSocial.id)\
                .filter(*filters_r1).group_by(RazonSocial.empresa).all()
            
            e_r2 = db.query(RazonSocial.empresa, func.sum(PeajeRegistro2.monto))\
                .join(Peaje, PeajeRegistro2.id_peaje == Peaje.id)\
                .join(BusesModel, PeajeRegistro2.id_bus == BusesModel.id)\
                .join(RazonSocial, PeajeRegistro2.empresa == RazonSocial.id)\
                .filter(*filters_r2).group_by(RazonSocial.empresa).all()
            
            emp_map = {}
            for r in e_r1 + e_r2:
                if r[0]: emp_map[r[0]] = emp_map.get(r[0], 0) + float(r[1] or 0)
            gasto_por_empresa = [{"empresa": k, "monto": v} for k, v in emp_map.items()]

            # 3b. Mes y Empresa
            me_r1 = db.query(m_expr1, a_expr1, RazonSocial.empresa, func.sum(PeajeRegistro.monto_total))\
                .join(Peaje, PeajeRegistro.id_peaje == Peaje.id)\
                .join(TSC, PeajeRegistro.tsc_info)\
                .join(BusesModel, TSC.id_bus == BusesModel.id)\
                .join(RazonSocial, TSC.empresa == RazonSocial.id)\
                .filter(*filters_r1).group_by(m_expr1, a_expr1, RazonSocial.empresa).all()

            me_r2 = db.query(m_expr2, a_expr2, RazonSocial.empresa, func.sum(PeajeRegistro2.monto))\
                .join(Peaje, PeajeRegistro2.id_peaje == Peaje.id)\
                .join(BusesModel, PeajeRegistro2.id_bus == BusesModel.id)\
                .join(RazonSocial, PeajeRegistro2.empresa == RazonSocial.id)\
                .filter(*filters_r2).group_by(m_expr2, a_expr2, RazonSocial.empresa).all()

            me_map = {}
            for r in me_r1 + me_r2:
                k = (int(r[0] or 0), int(r[1] or 0), str(r[2] or "Sin Empresa"))
                if k[0] > 0: me_map[k] = me_map.get(k, 0) + float(r[3] or 0)
            
            gasto_por_mes_empresa = [{"mes": k[0], "anio": k[1], "empresa": k[2], "monto": v} for k, v in me_map.items()]
            gasto_por_mes_empresa.sort(key=lambda x: (x['anio'], x['mes']))

            # 4. Top Peajes
            tp_r1 = db.query(Peaje.nombre_peaje, func.sum(PeajeRegistro.monto_total))\
                .join(Peaje, PeajeRegistro.id_peaje == Peaje.id)\
                .join(TSC, PeajeRegistro.tsc_info)\
                .join(BusesModel, TSC.id_bus == BusesModel.id)\
                .filter(*filters_r1).group_by(Peaje.nombre_peaje).all()
            
            tp_r2 = db.query(Peaje.nombre_peaje, func.sum(PeajeRegistro2.monto))\
                .join(Peaje, PeajeRegistro2.id_peaje == Peaje.id)\
                .join(BusesModel, PeajeRegistro2.id_bus == BusesModel.id)\
                .filter(*filters_r2).group_by(Peaje.nombre_peaje).all()
            
            tp_map = {}
            for r in tp_r1 + tp_r2:
                if r[0]: tp_map[r[0]] = tp_map.get(r[0], 0) + float(r[1] or 0)
            top_peajes = sorted([{"peaje": k, "monto": v} for k, v in tp_map.items()], key=lambda x: x['monto'], reverse=True)[:10]

            # 5. Top Buses
            tb_r1 = db.query(BusesModel.n_bus, func.sum(PeajeRegistro.monto_total))\
                .join(Peaje, PeajeRegistro.id_peaje == Peaje.id)\
                .join(TSC, PeajeRegistro.tsc_info)\
                .join(BusesModel, TSC.id_bus == BusesModel.id)\
                .filter(*filters_r1).group_by(BusesModel.n_bus).all()
            
            tb_r2 = db.query(BusesModel.n_bus, func.sum(PeajeRegistro2.monto))\
                .join(Peaje, PeajeRegistro2.id_peaje == Peaje.id)\
                .join(BusesModel, PeajeRegistro2.id_bus == BusesModel.id)\
                .filter(*filters_r2).group_by(BusesModel.n_bus).all()
            
            tb_map = {}
            for r in tb_r1 + tb_r2:
                if r[0]: tb_map[r[0]] = tb_map.get(r[0], 0) + float(r[1] or 0)
            top_buses = sorted([{"n_bus": k, "monto": v} for k, v in tb_map.items()], key=lambda x: x['monto'], reverse=True)[:10]

            return {
                "total_gastos": total_gastos,
                "promedio_mensual": total_gastos / len(gasto_por_mes) if gasto_por_mes else 0,
                "gasto_por_mes": gasto_por_mes,
                "gasto_por_empresa": gasto_por_empresa,
                "gasto_por_mes_empresa": gasto_por_mes_empresa,
                "top_peajes": top_peajes,
                "top_buses": top_buses
            }
        except Exception as e:
            print(f"CRITICAL ERROR IN PEAJES STATS: {str(e)}")
            import traceback
            traceback.print_exc()
            raise e
