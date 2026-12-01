from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from src.db.session import get_db
from src.middlewares.auth import get_current_user
from src.schemas.order import OrderCreate, OrderRead
from src.schemas.user import UserRead
from src.services import order as order_service

router = APIRouter(prefix='/orders', tags=['Orders'])


@router.post('', status_code=status.HTTP_201_CREATED)
def create_order(
    order: OrderCreate,
    db: Session = Depends(get_db),
    current_user: UserRead = Depends(get_current_user),
) -> OrderRead:
    return order_service.create_order(db, current_user.id, order)


@router.get('')
def get_orders(
    db: Session = Depends(get_db),
    current_user: UserRead = Depends(get_current_user),
) -> list[OrderRead]:
    return order_service.list_orders(db, current_user)


@router.get('/{order_id}')
def get_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: UserRead = Depends(get_current_user),
) -> OrderRead:
    return order_service.get_order(db, order_id, current_user)
