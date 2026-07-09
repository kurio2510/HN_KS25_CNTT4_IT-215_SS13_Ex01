from datetime import datetime
from typing import Any
from fastapi import HTTPException, Request, status
from sqlalchemy.orm import Session

try:
    from .models import MenuItem
    from .schemas import MenuItemCreate, MenuItemResponse, MenuItemUpdate
except ImportError: 
    from models import MenuItem
    from schemas import MenuItemCreate, MenuItemResponse, MenuItemUpdate

def create_response(status_code: int = 200, message: str | None = None, data: Any = None, errors: Any = None, path: str | None = None):
    return {
        "status_code": status_code,
        "message": message,
        "data": data,
        "errors": errors,
        "timestamp": datetime.now().isoformat(),
        "path": path,
    }

def get_menu_items(db: Session, request: Request):
    items = db.query(MenuItem).all()
    data = [MenuItemResponse.model_validate(item).model_dump() for item in items]
    return create_response(
        200,
        "Lấy danh sách thành công",
        data,
        None,
        str(request.url.path),
    )

def get_all_menu_items(db: Session, request: Request):
    return get_menu_items(db=db, request=request)

def create_menu_item(db: Session, item: MenuItemCreate, request: Request):
    if item.status not in ["AVAILABLE", "OUT_OF_STOCK"]:
        raise HTTPException(status_code=400, detail="Invalid status")
    if db.query(MenuItem).filter(MenuItem.dish_code == item.dish_code).first():
        raise HTTPException(status_code=400, detail="Dish code already exists")
    try:
        menu = MenuItem(**item.model_dump())
        db.add(menu)
        db.commit()
        db.refresh(menu)
        return create_response(
            200,
            "Thêm món ăn thành công",
            MenuItemResponse.model_validate(menu).model_dump(),
            None,
            str(request.url.path),
        )
    except Exception:
        db.rollback()
        raise

def get_menu_item_by_id(db: Session, item_id: int, request: Request):
    item = db.query(MenuItem).filter(MenuItem.id == item_id).first()
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Menu item not found",
        )
    return create_response(
        200,
        "Lấy thông tin thành công",
        MenuItemResponse.model_validate(item).model_dump(),
        None,
        str(request.url.path),
    )

def update_menu_item(db: Session, item_id: int, update: MenuItemUpdate, request: Request):
    menu = db.query(MenuItem).filter(MenuItem.id == item_id).first()
    if not menu:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Menu item not found",
        )
    try:
        data = update.model_dump(exclude_unset=True)
        if "status" in data and data["status"] not in ["AVAILABLE", "OUT_OF_STOCK"]:
            raise HTTPException(status_code=400, detail="Invalid status")
        if "dish_code" in data:
            check = db.query(MenuItem).filter(
                MenuItem.dish_code == data["dish_code"],
                MenuItem.id != item_id,
            ).first()
            if check:
                raise HTTPException(status_code=400, detail="Dish code already exists")
        for key, value in data.items():
            setattr(menu, key, value)
        db.commit()
        db.refresh(menu)
        return create_response(
            200,
            "Cập nhật món ăn thành công",
            MenuItemResponse.model_validate(menu).model_dump(),
            None,
            str(request.url.path),
        )
    except Exception:
        db.rollback()
        raise

def delete_menu_item(db: Session, item_id: int, request: Request):
    menu = db.query(MenuItem).filter(MenuItem.id == item_id).first()
    if not menu:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Menu item not found",
        )
    try:
        db.delete(menu)
        db.commit()

        return create_response(
            200,
            "Xóa món ăn thành công",
            None,
            None,
            str(request.url.path),
        )
    except Exception:
        db.rollback()
        raise
