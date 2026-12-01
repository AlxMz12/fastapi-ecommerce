from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from src.models.order import Order
from src.models.order_item import OrderItem


def get_all(db: Session) -> list[Order]:
    """Obtener todas las ordenes con sus items"""

    return list(db.scalars(
        select(Order).options(selectinload(Order.items)).order_by(Order.id)
    ))


def get_all_by_user(db: Session, user_id: int) -> list[Order]:
    """Obtener las ordenes de un usuario con sus items"""

    return list(db.scalars(
        select(Order)
        .where(Order.user_id == user_id)
        .options(selectinload(Order.items))
        .order_by(Order.id)
    ))


def get_by_id(db: Session, order_id: int) -> Optional[Order]:
    """Obtener orden por id con sus items"""

    return db.get(Order, order_id, options=[selectinload(Order.items)])


def create(db: Session, data: dict, items: list[dict]) -> Order:
    """Crear orden con sus items sin confirmar la transaccion"""

    order = Order(**data, items=[OrderItem(**item) for item in items])

    # Equivalente a insert
    db.add(order)

    # flush en lugar de commit: el servicio controla la transaccion completa
    db.flush()

    return order
