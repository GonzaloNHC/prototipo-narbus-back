from typing import Any, Dict, List

from pydantic import BaseModel


class EncomiendasListResponse(BaseModel):
    total: int
    skip: int
    limit: int
    items: List[Dict[str, Any]]

