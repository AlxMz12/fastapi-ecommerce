from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

import src.repositories.user as users_repo
from src.core.security import create_access_token, hash_password, verify_password
from src.models.user import USER_ROLE, User
from src.schemas.user import UserCreate, UserLogin


def register_user(db: Session, user_data: UserCreate) -> User:
    """Registra un usuario nuevo con rol 'user' y contraseña encriptada"""

    email = user_data.email.lower()
    if users_repo.get_by_email(db, email):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail='El correo electrónico ya está registrado',
        )

    data = {
        'email': email,
        'hashed_password': hash_password(user_data.password),
        'role': USER_ROLE,
    }
    try:
        return users_repo.create(db, data)
    except IntegrityError:
        # Otro registro concurrente pudo insertar el mismo correo
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail='El correo electrónico ya está registrado',
        )


def login_user(db: Session, credentials: UserLogin) -> str:
    """Valida las credenciales del usuario y devuelve un JWT"""

    user = users_repo.get_by_email(db, credentials.email.lower())
    if not user or not verify_password(credentials.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail='Correo electrónico o contraseña incorrectos',
            headers={'WWW-Authenticate': 'Bearer'},
        )
    return create_access_token(user.id, user.role)
