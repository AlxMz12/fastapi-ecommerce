from typing import Optional

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

import src.repositories.user as users_repo
from src.core.security import decode_access_token
from src.db.session import get_db
from src.models.user import ADMIN_ROLE
from src.schemas.user import UserRead

# auto_error=False para responder 401 con mensajes propios en lugar del error por defecto
bearer_scheme = HTTPBearer(auto_error=False)


def _unauthorized(detail: str) -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail=detail,
        headers={'WWW-Authenticate': 'Bearer'},
    )


def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> UserRead:
    """Valida el JWT del header Authorization y devuelve el usuario autenticado"""

    if credentials is None:
        raise _unauthorized('No se proporcionó un token de autenticación')

    try:
        payload = decode_access_token(credentials.credentials)
        user_id = int(payload['sub'])
    except jwt.ExpiredSignatureError:
        raise _unauthorized('El token ha expirado')
    except (jwt.InvalidTokenError, ValueError):
        raise _unauthorized('Token inválido')

    # El rol se lee desde la base de datos para reflejar cambios posteriores a la emision
    user = users_repo.get_by_id(db, user_id)
    if not user:
        raise _unauthorized('Token inválido')

    return UserRead.model_validate(user)


def require_admin(current_user: UserRead = Depends(get_current_user)) -> UserRead:
    """Permite el acceso solo a usuarios autenticados con rol 'admin'"""

    if current_user.role != ADMIN_ROLE:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail='No tienes permisos para realizar esta acción',
        )
    return current_user
