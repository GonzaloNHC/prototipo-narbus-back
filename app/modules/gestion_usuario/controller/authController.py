from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.deps import get_async_db
from app.modules.gestion_usuario.schemas.auth import LoginRequest, TokenResponse, UserCreate, UserResponse
from app.modules.gestion_usuario.service.authService import AuthService
from app.modules.gestion_usuario.service.userService import UserService

router = APIRouter(prefix="/auth", tags=["Autenticación"])

@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(user_data: UserCreate, db: AsyncSession = Depends(get_async_db)):
    try:
        return await UserService.register_user(
            db, 
            user_data.nombre, 
            user_data.correo, 
            user_data.password, 
            user_data.rol,
            user_data.edad
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/login", response_model=TokenResponse)
async def login(login_data: LoginRequest, db: AsyncSession = Depends(get_async_db)):
    service = AuthService(db)
    return await service.login(login_data)