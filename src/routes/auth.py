from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from src.db.session import get_db
from src.schemas.user import TokenRead, UserCreate, UserLogin, UserRead
from src.services import auth as auth_service

router = APIRouter(tags=['Auth'])


@router.post('/register', status_code=status.HTTP_201_CREATED)
def register(user: UserCreate, db: Session = Depends(get_db)) -> UserRead:
    return auth_service.register_user(db, user)


@router.post('/login')
def login(credentials: UserLogin, db: Session = Depends(get_db)) -> TokenRead:
    return TokenRead(access_token=auth_service.login_user(db, credentials))
