from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.modules.gestion_usuario.models.rol import RolModel

class RolRepository:

    @staticmethod
    async def get_by_name(db: AsyncSession, name: str):
        result = await db.execute(select(RolModel).where(RolModel.nombre == name))
        return result.scalar_one_or_none()

    @staticmethod
    async def get_by_id(db: AsyncSession, rol_id: int):
        result = await db.execute(select(RolModel).where(RolModel.id == rol_id))
        return result.scalar_one_or_none()