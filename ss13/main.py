from fastapi import Depends, FastAPI, Request
from sqlalchemy.orm import Session
from database import Base, engine, get_db
from exceptions import register_exception_handlers
from schemas import MenuItemCreate, MenuItemUpdate
from service import (
    create_menu_item,
    delete_menu_item,
    get_all_menu_items,
    get_menu_item_by_id,
    update_menu_item,
)

Base.metadata.create_all(bind=engine)
app = FastAPI()
register_exception_handlers(app)

@app.post("/menu-items")
def create_item(item: MenuItemCreate, request: Request, db: Session = Depends(get_db)):
    return create_menu_item(db=db, item=item, request=request)

@app.get("/menu-items")
def get_all(request: Request, db: Session = Depends(get_db)):
    return get_all_menu_items(db=db, request=request)

@app.get("/menu-items/{item_id}")
def get_item(item_id: int, request: Request, db: Session = Depends(get_db)):
    return get_menu_item_by_id(db=db, item_id=item_id, request=request)

@app.put("/menu-items/{item_id}")
def update_item(item_id: int, update: MenuItemUpdate, request: Request, db: Session = Depends(get_db)):
    return update_menu_item(db=db, item_id=item_id, update=update, request=request)

@app.delete("/menu-items/{item_id}")
def delete_item(item_id: int, request: Request, db: Session = Depends(get_db)):
    return delete_menu_item(db=db, item_id=item_id, request=request)
