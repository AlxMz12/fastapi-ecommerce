from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

import src.repositories.product as products_repo
from src.db.session import get_db
from src.middlewares.auth import require_admin
from src.schemas.product import ProductRead, ProductCreate, ProductUpdate

router = APIRouter(tags=['Products'])


@router.get('/products')
def get_products(db: Session = Depends(get_db)) -> list[ProductRead]:
    return products_repo.get_all(db)


@router.post(
    '/products',
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_admin)],
)
def create_product(product: ProductCreate, db: Session = Depends(get_db)) -> ProductRead:
    return products_repo.create(db, product.model_dump())


@router.put('/products/{product_id}', dependencies=[Depends(require_admin)])
def update_product(
    product_id: int, product: ProductUpdate, db: Session = Depends(get_db),
) -> ProductRead:
    current = products_repo.get_by_id(db, product_id)
    if not current:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail='El producto no existe',
        )
    return products_repo.update(db, current, product.model_dump(exclude_unset=True))


@router.delete('/products/{product_id}', dependencies=[Depends(require_admin)])
def delete_product(product_id: int, db: Session = Depends(get_db)) -> dict:
    product = products_repo.get_by_id(db, product_id)
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail='El producto no existe',
        )
    products_repo.delete(db, product)
    return {'message': 'Producto eliminado'}
