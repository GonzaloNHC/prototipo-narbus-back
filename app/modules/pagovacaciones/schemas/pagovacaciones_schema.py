from typing import Any, Dict, List, Optional

from pydantic import BaseModel


class PagovacacionesHealth(BaseModel):
    status: str
    database: Optional[str] = None
    server_version: Optional[str] = None


class PagovacacionesTable(BaseModel):
    name: str
    type: str
    rows_estimate: Optional[int] = None


class PagovacacionesColumn(BaseModel):
    name: str
    type: str
    nullable: bool
    key: Optional[str] = None
    default: Optional[str] = None
    extra: Optional[str] = None


class PagovacacionesRowsResponse(BaseModel):
    table: str
    limit: int
    offset: int
    total: int
    rows: List[Dict[str, Any]]
