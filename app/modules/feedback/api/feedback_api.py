from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from datetime import date
from typing import Optional, List

from app.core.deps import get_db, check_role
from app.modules.gestion_usuario.models.rol import Role
from app.modules.feedback.controller.feedback_controller import FeedbackController
from app.modules.feedback.schemas.feedback_schema import (
    FeedbackDashboard,
    FeedbackKPISummary,
    FeedbackMetric,
    FeedbackListResponse,
    FeedbackRead,
    FeedbackUpdate,
    TicketData,
)

router = APIRouter(
    prefix="/feedback", 
    tags=["Feedback KPI"],
    dependencies=[Depends(check_role([Role.ADMIN, Role.SERVICIO_CLIENTE]))]
)


@router.get("/list", response_model=FeedbackListResponse)
def get_feedbacks(
    page: int = Query(1, ge=1),
    limit: Optional[int] = Query(
        None,
        description="Opcional. Si no se provee, retorna todos los registros del periodo.",
    ),
    fecha_inicio: Optional[date] = Query(None),
    fecha_fin: Optional[date] = Query(None),
    ruta: Optional[List[str]] = Query(None),
    bus: Optional[List[str]] = Query(None),
    conductor: Optional[List[str]] = Query(None),
    contactado: Optional[bool] = Query(None),
    origen_web: Optional[List[str]] = Query(None),
    clasificacion: Optional[List[str]] = Query(None),
    pasaje: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    """Retorna el listado paginado de feedbacks con filtros."""
    return FeedbackController.get_feedbacks(
        db, page, limit, fecha_inicio, fecha_fin, ruta, bus, conductor, contactado, origen_web, clasificacion, pasaje
    )


@router.get("/stats/summary", response_model=FeedbackKPISummary)
def get_feedback_summary(
    fecha_inicio: Optional[date] = Query(None),
    fecha_fin: Optional[date] = Query(None),
    ruta: Optional[List[str]] = Query(None),
    bus: Optional[List[str]] = Query(None),
    conductor: Optional[List[str]] = Query(None),
    contactado: Optional[bool] = Query(None),
    origen_web: Optional[List[str]] = Query(None),
    clasificacion: Optional[List[str]] = Query(None),
    pasaje: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    """Retorna los promedios globales de satisfacción (KPIs)."""
    return FeedbackController.get_kpi_summary(
        db, fecha_inicio, fecha_fin, ruta, bus, conductor, contactado, origen_web, clasificacion, pasaje
    )


@router.get("/analytics/routes", response_model=List[FeedbackMetric])
def get_metrics_by_route(
    fecha_inicio: Optional[date] = Query(None),
    fecha_fin: Optional[date] = Query(None),
    ruta: Optional[List[str]] = Query(None),
    bus: Optional[List[str]] = Query(None),
    conductor: Optional[List[str]] = Query(None),
    contactado: Optional[bool] = Query(None),
    origen_web: Optional[List[str]] = Query(None),
    clasificacion: Optional[List[str]] = Query(None),
    pasaje: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    """Retorna el ranking de satisfacción por ruta."""
    return FeedbackController.get_metrics_by_route(
        db, fecha_inicio, fecha_fin, ruta, bus, conductor, contactado, origen_web, clasificacion, pasaje
    )


@router.get("/analytics/conductores", response_model=List[FeedbackMetric])
def get_metrics_by_conductor(
    fecha_inicio: Optional[date] = Query(None),
    fecha_fin: Optional[date] = Query(None),
    ruta: Optional[List[str]] = Query(None),
    bus: Optional[List[str]] = Query(None),
    conductor: Optional[List[str]] = Query(None),
    contactado: Optional[bool] = Query(None),
    origen_web: Optional[List[str]] = Query(None),
    clasificacion: Optional[List[str]] = Query(None),
    pasaje: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    """Retorna el ranking de satisfacción por conductor."""
    return FeedbackController.get_metrics_by_conductor(
        db, fecha_inicio, fecha_fin, ruta, bus, conductor, contactado, origen_web, clasificacion, pasaje
    )


@router.get("/analytics/time", response_model=List[FeedbackMetric])
def get_metrics_by_time(
    fecha_inicio: Optional[date] = Query(None),
    fecha_fin: Optional[date] = Query(None),
    ruta: Optional[List[str]] = Query(None),
    bus: Optional[List[str]] = Query(None),
    conductor: Optional[List[str]] = Query(None),
    contactado: Optional[bool] = Query(None),
    origen_web: Optional[List[str]] = Query(None),
    clasificacion: Optional[List[str]] = Query(None),
    pasaje: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    """Retorna la evolución temporal de los reclamos."""
    return FeedbackController.get_metrics_by_time(
        db, fecha_inicio, fecha_fin, ruta, bus, conductor, contactado, origen_web, clasificacion, pasaje
    )


@router.get("/analytics/source", response_model=List[FeedbackMetric])
def get_metrics_by_source(
    fecha_inicio: Optional[date] = Query(None),
    fecha_fin: Optional[date] = Query(None),
    ruta: Optional[List[str]] = Query(None),
    bus: Optional[List[str]] = Query(None),
    conductor: Optional[List[str]] = Query(None),
    contactado: Optional[bool] = Query(None),
    origen_web: Optional[List[str]] = Query(None),
    clasificacion: Optional[List[str]] = Query(None),
    pasaje: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    """Retorna la distribución por origen de reclamo."""
    return FeedbackController.get_metrics_by_source(
        db, fecha_inicio, fecha_fin, ruta, bus, conductor, contactado, origen_web, clasificacion, pasaje
    )


@router.get("/dashboard/full", response_model=FeedbackDashboard)
def get_feedback_dashboard_full(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=5000),
    fecha_inicio: Optional[date] = Query(None),
    fecha_fin: Optional[date] = Query(None),
    ruta: Optional[List[str]] = Query(None),
    bus: Optional[List[str]] = Query(None),
    conductor: Optional[List[str]] = Query(None),
    contactado: Optional[bool] = Query(None),
    origen_web: Optional[List[str]] = Query(None),
    clasificacion: Optional[List[str]] = Query(None),
    pasaje: Optional[str] = Query(None),
    include_list: bool = Query(True),
    db: Session = Depends(get_db),
):
    """
    Retorna toda la información (Listado, KPIs y Gráficos) en una sola respuesta.
    Ideal para la carga inicial del dashboard.
    """
    return FeedbackController.get_dashboard(
        db, page, limit, fecha_inicio, fecha_fin, ruta, bus, conductor, contactado, origen_web, clasificacion, pasaje, include_list
    )


@router.get("/{feedback_id}", response_model=FeedbackRead)
def get_feedback_by_id(feedback_id: str, db: Session = Depends(get_db)):
    """Retorna el detalle de un feedback específico por su ID."""
    db_obj = FeedbackController.get_by_id(db, feedback_id)
    if not db_obj:
        raise HTTPException(status_code=404, detail="Feedback no encontrado")
    return db_obj


@router.put("/{feedback_id}", response_model=FeedbackRead)
def update_feedback(
    feedback_id: str, data: FeedbackUpdate, db: Session = Depends(get_db)
):
    """Actualiza campos de gestión de un feedback (Contactado, Observaciones)."""
    db_obj = FeedbackController.update_feedback(
        db, feedback_id, data.dict(exclude_unset=True)
    )
    if not db_obj:
        raise HTTPException(
            status_code=404, detail="Feedback no encontrado o no se pudo actualizar"
        )
    return db_obj


@router.get("/search-ticket/{id_pasaje}", response_model=TicketData)
def search_ticket_data(id_pasaje: str, db: Session = Depends(get_db)):
    """Busca los datos de un pasaje y su servicio asociado (choferes, ruta, bus) para precargar formularios."""
    result = FeedbackController.search_ticket_data(db, id_pasaje)
    if not result:
        raise HTTPException(status_code=404, detail="Pasaje no encontrado")
    return result


from fastapi import File, Form, UploadFile

@router.post("/{feedback_id}/reevaluar", response_model=FeedbackRead)
async def reevaluar_calificacion(
    feedback_id: str,
    puntualidad: float = Form(...),
    servicio: float = Form(...),
    calidad: float = Form(...),
    limpieza: float = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """
    Re-evalúa una calificación: actualiza las notas en la tabla raw respectiva,
    guarda el archivo de evidencia en 'evidencia_calificaciones' y marca la
    gestión como re_evaluada = True.
    """
    return await FeedbackController.reevaluar_calificacion(
        db=db,
        feedback_id=feedback_id,
        puntualidad=puntualidad,
        servicio=servicio,
        calidad=calidad,
        limpieza=limpieza,
        file=file
    )

# --- NUEVOS ENDPOINTS DE ENCUESTAS DE SATISFACCIÓN ---

from app.modules.feedback.schemas.encuesta_schema import EncuestaCreate, EncuestaRead, EncuestaUpdate
from app.modules.feedback.repository.encuesta_repository import EncuestaRepository

@router.post("/encuestas", response_model=EncuestaRead)
def create_encuesta(data: EncuestaCreate, db: Session = Depends(get_db)):
    """
    Registra una nueva encuesta de satisfacción en la base de datos Neon.
    """
    # Verificar si ya existe una encuesta para este pasaje
    existing = EncuestaRepository.get_encuesta_by_id_pasaje(db, data.id_pasaje)
    if existing:
        raise HTTPException(
            status_code=400,
            detail="Este pasaje ya cuenta con una encuesta registrada."
        )
    try:
        return EncuestaRepository.create_encuesta(db, data)
    except Exception as e:
        import traceback
        print(f"[ERROR create_encuesta] {type(e).__name__}: {e}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Error interno al guardar la encuesta: {str(e)}")


@router.get("/encuestas/list", response_model=List[EncuestaRead])
def list_encuestas(
    page: int = Query(1, ge=1),
    limit: int = Query(50, ge=1, le=5000),
    db: Session = Depends(get_db)
):
    """
    Retorna el listado paginado del historial de encuestas ingresadas.
    """
    return EncuestaRepository.get_encuestas_paginado(db, page=page, limit=limit)


@router.get("/encuestas/{encuesta_id}", response_model=EncuestaRead)
def get_encuesta_by_id(encuesta_id: int, db: Session = Depends(get_db)):
    """
    Retorna el detalle de una encuesta específica por su ID.
    """
    db_obj = EncuestaRepository.get_encuesta_by_id(db, encuesta_id)
    if not db_obj:
        raise HTTPException(status_code=404, detail="Encuesta no encontrada")
    return db_obj


@router.put("/encuestas/{encuesta_id}", response_model=EncuestaRead)
def update_encuesta(encuesta_id: int, data: EncuestaUpdate, db: Session = Depends(get_db)):
    """
    Actualiza una encuesta de satisfacción existente.
    """
    db_obj = EncuestaRepository.update_encuesta(db, encuesta_id, data.dict(exclude_unset=True))
    if not db_obj:
        raise HTTPException(status_code=404, detail="Encuesta no encontrada")
    return db_obj


@router.delete("/encuestas/{encuesta_id}")
def delete_encuesta(encuesta_id: int, db: Session = Depends(get_db)):
    """
    Elimina físicamente una encuesta de satisfacción del sistema de forma permanente.
    """
    success = EncuestaRepository.delete_encuesta(db, encuesta_id)
    if not success:
        raise HTTPException(status_code=404, detail="Encuesta no encontrada")
    return {"detail": "Encuesta eliminada exitosamente"}




