from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import func, select, update, delete
from app.modules.gestion_usuario.models.user import UsuarioModel

class UserRepository:

    @staticmethod
    async def get_by_email(db: AsyncSession, email: str):
        normalized_email = (email or "").strip().lower()
        if not normalized_email:
            return None

        query = select(UsuarioModel).where(
            func.lower(func.trim(UsuarioModel.correo)) == normalized_email
        )
        result = await db.execute(query)
        return result.scalar_one_or_none()

    @staticmethod
    async def get_by_id(db: AsyncSession, user_id: int):
        query = select(UsuarioModel).where(UsuarioModel.id == user_id)
        result = await db.execute(query)
        return result.scalar_one_or_none()

    @staticmethod
    async def create(db: AsyncSession, user: UsuarioModel):
        db.add(user)
        await db.commit()
        await db.refresh(user)
        return user
    
    @staticmethod
    async def update(db: AsyncSession, user):
        """
        Recibe un objeto UsuarioModel ya modificado.
        Solo hace commit y refresh.
        """
        db.add(user)       
        await db.commit()
        await db.refresh(user)
        return user
    
    @staticmethod
    async def get_all(db: AsyncSession):
        query = select(UsuarioModel).where(UsuarioModel.estado == True)
        result = await db.execute(query)
        return result.scalars().all()
    
    @staticmethod
    async def toggle_status(db: AsyncSession, user_id: int):
        # Rota el estado del usuario (si es True pasa a False, y viceversa)
        user = await UserRepository.get_by_id(db, user_id)
        if not user:
            return False
        
        user.estado = not user.estado
        await db.commit()
        await db.refresh(user)
        return True
