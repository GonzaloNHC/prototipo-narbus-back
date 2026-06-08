from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.deps import get_db
from app.modules.encomiendas.repository.encomienda_repository import EncomiendaRepository
from app.modules.encomiendas.schemas.encomienda_schema import EncomiendasListResponse


router = APIRouter(prefix="/encomiendas", tags=["Encomiendas"])


@router.get("/", response_model=EncomiendasListResponse)
def get_encomiendas(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    search: Optional[str] = Query(None, description="Busca por codigo, folio, origen, destino, remitente, destinatario o estado si esas columnas existen."),
    db: Session = Depends(get_db),
):
    """
    Obtiene encomiendas desde public.encomiendas con un distintivo por registro.
    """
    return EncomiendaRepository(db).list(skip=skip, limit=limit, search=search)
