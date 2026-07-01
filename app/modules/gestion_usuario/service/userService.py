from fastapi import HTTPException
from app.modules.gestion_usuario.repository.UserRepository import UserRepository
from app.modules.gestion_usuario.models.user import UsuarioModel
from app.core.security import hash_password, verify_password
from app.core.jwt import create_access_token
from sqlalchemy.ext.asyncio import AsyncSession
from app.modules.gestion_usuario.schemas.user import UsuarioUpdate

class UserService:

    @staticmethod
    def _map_rol_to_descripcion(rol: str) -> str:
        from app.modules.gestion_usuario.models.rol import Role
        mapping = {
            Role.ADMIN.value: "Administrador",
            Role.ANALISTA_FLOTA.value: "Analista de Flota",
            Role.SERVICIO_CLIENTE.value: "Servicio al Cliente"
        }
        return mapping.get(str(rol), "Usuario")

    @staticmethod
    async def register_user(db: AsyncSession, nombre: str, correo: str, password: str, rol: str = "2", edad: int = None):
        normalized_email = (correo or "").strip().lower()
        user = await UserRepository.get_by_email(db, normalized_email)
        if user:
            raise ValueError("El usuario ya existe")

        hashed = hash_password(password)
        from app.modules.gestion_usuario.models.rol import Role
        role_value = rol.value if isinstance(rol, Role) else str(rol)
        descripcion = UserService._map_rol_to_descripcion(role_value)

        new_user = UsuarioModel(
            nombre=nombre,
            correo=normalized_email,
            contraseña=hashed,
            rol=role_value,
            descripcion=descripcion,
            edad=edad if edad is not None else 0, # Evitamos el error de NOT NULL en la DB
            estado=True
        )

        return await UserRepository.create(db, new_user)


    @staticmethod
    async def authenticate(db: AsyncSession, email: str, password: str):
        user = await UserRepository.get_by_email(db, email)
        if not user:
            return None
        
        # En la base de datos Neon la columna es 'contraseña'
        if not verify_password(password, user.contraseña):
            return None

        if not user.estado:
            return None

        token = create_access_token({"sub": str(user.id)})
        return token
    

    # ============================
    # MÉTODOS DE OBTENCIÓN
    # ============================
    @staticmethod
    async def get_user_by_id(db: AsyncSession, user_id: int):
        user = await UserRepository.get_by_id(db, user_id)
        if not user:
            raise ValueError("Usuario no encontrado")
        return user

    @staticmethod
    async def get_all_users(db: AsyncSession):
        return await UserRepository.get_all(db)


    # ============================
    # UPDATE USER
    # ============================
    @staticmethod
    async def update_user(db: AsyncSession, user_id: int, data: UsuarioUpdate):

        user = await UserRepository.get_by_id(db, user_id)
        if not user:
            raise ValueError("Usuario no encontrado")

        if data.nombre is not None:
            user.nombre = data.nombre

        if data.correo is not None:
            normalized_email = data.correo.strip().lower()
            existing_user = await UserRepository.get_by_email(db, normalized_email)
            if existing_user and existing_user.id != user.id:
                raise ValueError("El email ya está registrado por otro usuario")
            user.correo = normalized_email

        if data.rol is not None:
            from app.modules.gestion_usuario.models.rol import Role
            # Si el rol es un objeto Role (Enum), extraemos su valor (.value)
            role_value = data.rol.value if isinstance(data.rol, Role) else str(data.rol)
            user.rol = role_value
            user.descripcion = UserService._map_rol_to_descripcion(role_value)
            
        if data.edad is not None:
            user.edad = data.edad

        if data.password is not None:
            user.contraseña = hash_password(data.password)

        updated_user = await UserRepository.update(db, user)
        return updated_user
    
    
    @staticmethod
    async def toggle_user_status(db: AsyncSession, user_id: int):
        user = await UserRepository.get_by_id(db, user_id)

        if not user:
            raise HTTPException(status_code=404, detail="Usuario no encontrado")

        return await UserRepository.toggle_status(db, user_id)
