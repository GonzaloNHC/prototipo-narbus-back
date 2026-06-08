from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_async_db, check_role
from app.modules.gestion_usuario.models.rol import Role
from app.modules.gestion_usuario.schemas.user import (
    UsuarioCreate,
    UsuarioUpdate,
    UsuarioResponse
)
from app.modules.gestion_usuario.service.userService import UserService
from app.modules.gestion_usuario.repository.UserRepository import UserRepository

router = APIRouter(
    prefix="/usuarios", 
    tags=["Usuarios"]
)


# ============================
# Crear usuario
# ============================
@router.post("/", response_model=UsuarioResponse, dependencies=[Depends(check_role([Role.ADMIN]))])
async def create_user(data: UsuarioCreate, db: AsyncSession = Depends(get_async_db)):
    try:
        user = await UserService.register_user(
            db=db,
            nombre=data.nombre,
            correo=data.correo,
            password=data.password,
            rol=data.rol,
            edad=data.edad
        )
        return user

    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


# ============================
# Obtener un usuario por ID
# ============================
@router.get("/{user_id}", response_model=UsuarioResponse, dependencies=[Depends(check_role([Role.ADMIN, Role.ANALISTA_FLOTA, Role.SERVICIO_CLIENTE]))])
async def get_user(user_id: int, db: AsyncSession = Depends(get_async_db)):
    try:
        user = await UserService.get_user_by_id(db, user_id)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Usuario no encontrado")

    return user


# ============================
# Actualizar usuario
# ============================
@router.put("/{user_id}", response_model=UsuarioResponse, dependencies=[Depends(check_role([Role.ADMIN]))])
async def update_user(user_id: int, data: UsuarioUpdate, db: AsyncSession = Depends(get_async_db)):
    try:
        updated_user = await UserService.update_user(db, user_id, data)
        return updated_user

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


# ============================
# Listar usuarios
# ============================
@router.get("/", response_model=list[UsuarioResponse], dependencies=[Depends(check_role([Role.ADMIN, Role.ANALISTA_FLOTA, Role.SERVICIO_CLIENTE]))])
async def list_users(db: AsyncSession = Depends(get_async_db)):
    return await UserService.get_all_users(db)


@router.delete("/{user_id}", dependencies=[Depends(check_role([Role.ADMIN]))])
async def toggle_user_status(user_id: int, db: AsyncSession = Depends(get_async_db)):
    return await UserService.toggle_user_status(db, user_id)