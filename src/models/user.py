from sqlalchemy import CheckConstraint, Column, DateTime, Integer, String, func

from src.db.session import Base

USER_ROLE = 'user'
ADMIN_ROLE = 'admin'


class User(Base):

    # Nombre de la tabla
    __tablename__ = 'users'

    # Definicion de reglas
    __table_args__ = (
        CheckConstraint(f"role IN ('{USER_ROLE}', '{ADMIN_ROLE}')", name='ck_users_role_valid'),
    )

    # Columnas
    id = Column(Integer, primary_key=True)
    email = Column(String(255), unique=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    role = Column(String(50), nullable=False, default=USER_ROLE, server_default=USER_ROLE)
    created_at = Column(DateTime, nullable=False, server_default=func.now())
