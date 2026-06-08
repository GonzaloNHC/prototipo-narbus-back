from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException, status
from app.modules.gestion_usuario.repository.UserRepository import UserRepository
from app.core.security import verify_password
from app.core.jwt import create_access_token
from app.modules.gestion_usuario.schemas.auth import LoginRequest

class AuthService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def login(self, login_data: LoginRequest):
        usuario = await UserRepository.get_by_email(self.db, login_data.correo)

        if not usuario:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Credenciales incorrectas",
            )

        # En la base de datos Neon la columna es 'contraseña'
        if not verify_password(login_data.password, usuario.contraseña):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Credenciales incorrectas",
            )
        
        if not usuario.estado:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Usuario inactivo. Contacte al administrador.",
            )

        token = create_access_token({"sub": str(usuario.id)})

        return {"access_token": token, "token_type": "bearer"}