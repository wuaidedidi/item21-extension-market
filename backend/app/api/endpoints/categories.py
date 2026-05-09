from sqlalchemy import select
from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends

from app.core.deps import require_roles
from app.core.response import AppError, api_response
from app.db.session import get_db
from app.models.category import ExtensionCategory
from app.models.extension import Extension
from app.schemas.category import CategoryCreateRequest, CategoryOut, CategoryUpdateRequest
from app.services.market import serialize_category


router = APIRouter(prefix="/categories", tags=["插件分类"])


@router.get("")
def list_categories(db: Session = Depends(get_db)):
    categories = db.execute(select(ExtensionCategory).order_by(ExtensionCategory.sort_order.asc(), ExtensionCategory.id.asc())).scalars().all()
    return api_response([serialize_category(item) for item in categories])


@router.post("", dependencies=[Depends(require_roles("admin"))])
def create_category(payload: CategoryCreateRequest, db: Session = Depends(get_db)):
    existed = db.execute(select(ExtensionCategory).where(ExtensionCategory.name == payload.name)).scalar_one_or_none()
    if existed:
        raise AppError("分类名称已存在")
    item = ExtensionCategory(name=payload.name, description=payload.description, sort_order=payload.sort_order)
    db.add(item)
    db.commit()
    db.refresh(item)
    return api_response(serialize_category(item), "分类已创建")


@router.put("/{category_id}", dependencies=[Depends(require_roles("admin"))])
def update_category(category_id: int, payload: CategoryUpdateRequest, db: Session = Depends(get_db)):
    item = db.get(ExtensionCategory, category_id)
    if not item:
        raise AppError("分类不存在")
    existed = db.execute(select(ExtensionCategory).where(ExtensionCategory.name == payload.name, ExtensionCategory.id != category_id)).scalar_one_or_none()
    if existed:
        raise AppError("分类名称已存在")
    item.name = payload.name
    item.description = payload.description
    item.sort_order = payload.sort_order
    db.commit()
    db.refresh(item)
    return api_response(serialize_category(item), "分类已更新")


@router.delete("/{category_id}", dependencies=[Depends(require_roles("admin"))])
def delete_category(category_id: int, db: Session = Depends(get_db)):
    item = db.get(ExtensionCategory, category_id)
    if not item:
        raise AppError("分类不存在")
    count = db.execute(select(Extension).where(Extension.category_id == category_id)).scalars().first()
    if count:
        raise AppError("该分类下已有模块，无法删除")
    db.delete(item)
    db.commit()
    return api_response(None, "分类已删除")
