from sqlalchemy import CheckConstraint, Column, DateTime, ForeignKey, Integer, Numeric, String, func
from sqlalchemy.orm import relationship

from src.db.session import Base


class Order(Base):

    # Nombre de la tabla
    __tablename__ = 'orders'

    # Definicion de reglas
    __table_args__ = (
        CheckConstraint('total_amount >= 0', name='ck_orders_total_amount_non_negative'),
    )

    # Columnas
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False, index=True)
    status = Column(String(50), nullable=False, default='pending', server_default='pending')
    total_amount = Column(Numeric(10, 2), nullable=False)
    created_at = Column(DateTime, nullable=False, server_default=func.now())

    # Items que componen la orden
    items = relationship('OrderItem', back_populates='order', cascade='all, delete-orphan')
