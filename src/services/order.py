from decimal import Decimal

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

import src.repositories.order as orders_repo
import src.repositories.product as products_repo
from src.models.order import Order
from src.models.user import ADMIN_ROLE
from src.schemas.order import OrderCreate
from src.schemas.user import UserRead


def create_order(db: Session, user_id: int, order_data: OrderCreate) -> Order:
    """Crea una orden validando productos y stock, y descuenta el stock en una sola transaccion"""

    product_ids = [item.product_id for item in order_data.items]
    if len(product_ids) != len(set(product_ids)):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail='La orden contiene productos repetidos',
        )

    try:
        products = {
            product.id: product
            for product in products_repo.get_by_ids_for_update(db, product_ids)
        }

        # Validar todos los items antes de modificar cualquier registro
        for item in order_data.items:
            product = products.get(item.product_id)
            if product is None:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f'El producto con id {item.product_id} no existe',
                )
            if not product.is_active:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f'El producto con id {item.product_id} no está activo',
                )
            if product.stock < item.quantity:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f'Stock insuficiente para el producto con id {item.product_id}',
                )

        total_amount = Decimal('0.00')
        order_items = []
        for item in order_data.items:
            product = products[item.product_id]
            product.stock -= item.quantity
            total_amount += product.price * item.quantity
            order_items.append({
                'product_id': product.id,
                'quantity': item.quantity,
                'unit_price': product.price,
            })

        order = orders_repo.create(
            db, {'user_id': user_id, 'total_amount': total_amount}, order_items,
        )
        db.commit()
    except Exception:
        db.rollback()
        raise

    db.refresh(order)
    return order


def list_orders(db: Session, current_user: UserRead) -> list[Order]:
    """Lista todas las ordenes si el usuario es admin; si no, solo las suyas"""

    if current_user.role == ADMIN_ROLE:
        return orders_repo.get_all(db)
    return orders_repo.get_all_by_user(db, current_user.id)


def get_order(db: Session, order_id: int, current_user: UserRead) -> Order:
    """Obtiene el detalle de una orden si pertenece al usuario o si este es admin"""

    order = orders_repo.get_by_id(db, order_id)
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail='La orden no existe',
        )
    if order.user_id != current_user.id and current_user.role != ADMIN_ROLE:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail='No tienes permisos para ver esta orden',
        )
    return order
