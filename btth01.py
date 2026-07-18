from datetime import datetime
from typing import Literal, Optional

from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import Column, create_engine , Column, Integer , String , Float 
from sqlalchemy.orm import Session , sessionmaker , declarative_base

DATABASE_URL = "mysql+pymysql://root:021206@localhost:3306/ss13_db"

engine = create_engine(DATABASE_URL)

SessionLocal = sessionmaker(
    autoflush=False,
    autocommit= False,
    bind=engine
)
Base = declarative_base()

app = FastAPI()
class MenuItem(Base):
    __tablename__ = "menu_items"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    dish_code = Column(String(50), unique=True, nullable=False, index=True)
    dish_name = Column(String(100), nullable=False)
    calorie_count = Column(Integer, nullable=False)
    price = Column(Float, nullable=False)
    status = Column(String(30), default="AVAILABLE", nullable=False)

class MenuItemCreate(BaseModel):
    dish_code: str= Field(...,min_length=1)
    dish_name: str = Field(...,min_length=1)
    calorie_count: int = Field(...,gt=0)
    price: float = Field(...,gt=0)
    status: Literal["AVAILABLE", "OUT_OF_STOCK"] = "AVAILABLE"

class MenuItemUpdate(BaseModel):
    dish_code: Optional[str] = None
    dish_name: Optional[str] = Field(None, min_length=1)
    calorie_count: Optional[int] = Field(None, gt=0)
    price: Optional[float] = Field(None, gt=0)
    status: Optional[Literal["AVAILABLE", "OUT_OF_STOCK"]] = None


def get_db():
    db=SessionLocal()
    try:
        yield db
    finally:
        db.close()
@app.post("/menu-items")
def add_menu_item(create: MenuItemCreate, db: Session = Depends(get_db)):
    try:
        exist = db.query(MenuItem).filter(MenuItem.dish_code == create.dish_code).first()

        if exist:
            raise HTTPException(
                status_code=400,
                detail="dish_code không được trùng"
            )

        new_item = MenuItem(**create.model_dump())

        db.add(new_item)
        db.commit()
        db.refresh(new_item)

        return {
            "statusCode": 200,
        "message": "Thêm món ăn mới thành công",
        "error": None,
        "data": new_item,
        "path": "/menu-items",
        "timestamp": datetime.utcnow().isoformat()+"Z"
        }

    except HTTPException:
        db.rollback()
        raise

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Lỗi hệ thống"
        )
@app.get("/menu_item")
def get_menu_item_all(db:Session = Depends(get_db)):
    menu_istem = db.query(MenuItem).all()
    return {
        "statusCode": 200,
        "message": "Lấy thành công",
        "error": None,
        "data": menu_istem,
        "path": "/menu-items",
        "timestamp": datetime.utcnow().isoformat()+"Z"
    }
@app.get("/menu-items/{item_id}")
def get_menu_item(item_id:int , db:Session = Depends(get_db)):
    menu_item = db.query(MenuItem).filter(MenuItem.id == item_id).first()
    if menu_item is None:
        raise HTTPException(
            status_code=404,
            detail={
                "statusCode": 404,
                "message": "Menu item not found",
                "error": "Not Found",
                "data": None,
                "path": f"/menu-items/{item_id}",
                "timestamp": datetime.utcnow().isoformat()+"Z"
                }
        )
    return {      
        "statusCode": 200,
        "message": "Lấy thành công",
        "error": None,
        "data": menu_item,
        "path": f"/menu-items/{item_id}",
        "timestamp": datetime.utcnow().isoformat()+"Z"
    }
@app.put("/menu-items/{item_id}")
def update_menu_item(item_id: int,update: MenuItemUpdate,db: Session =Depends(get_db)):
    try:
        menu_item = db.query(MenuItem).filter(MenuItem.id == item_id).first()

        if menu_item is None:
            raise HTTPException(
                status_code=404,
                detail={ 
                        "statusCode": 404, 
                        "message": "Menu item not found", 
                        "error": "Not Found",
                        "data": None, 
                        "path": f"/menu-items/{item_id}", 
                        "timestamp": datetime.utcnow().isoformat()+"Z"
                     }
            )
        if update.dish_code:
            exist = db.query(MenuItem).filter(MenuItem.dish_code == update.dish_code,MenuItem.id != item_id).first()
            if exist:
                raise HTTPException(
                    status_code=400,
                    detail={ 
                        "statusCode": 404, 
                        "message": "Menu item not found", 
                        "error": "Not Found", 
                        "data": None, 
                        "path": f"/menu-items/{item_id}", 
                        "timestamp": datetime.utcnow().isoformat()+"Z"
                     }
                )

        update_data = update.model_dump(exclude_unset=True)

        for key, value in update_data.items():
            setattr(menu_item, key, value)

        db.commit()
        db.refresh(menu_item)

        return { 
            "statusCode": 200, 
            "message": "Cập nhật thành công", 
            "error": None, "data": menu_item, 
            "path": f"/menu-items/{item_id}", 
            "timestamp": datetime.utcnow().isoformat()+"Z" 
            }
    except HTTPException:
        db.rollback()
        raise

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Lỗi hệ thống"
        )
@app.delete("/menu-items/{item_id}")
def delete_menu_item(item_id: int, db: Session = Depends(get_db)):
    try:
        menu_item = db.query(MenuItem).filter(MenuItem.id == item_id).first()
        if menu_item is None:
            raise HTTPException(
                status_code=404,
                detail={ 
                    "statusCode": 404, 
                    "message": "Menu item not found", 
                    "error": "Not Found", "data": None, 
                    "path": f"/menu-items/{item_id}", 
                    "timestamp": datetime.utcnow().isoformat()+"Z" 
                    }
            )

        db.delete(menu_item)
        db.commit()

        return { 
            "statusCode": 200,
            "message": "Xóa món ăn thành công", 
            "error": None, "data": menu_item, 
            "path": f"/menu-items/{item_id}", 
            "timestamp": datetime.utcnow().isoformat()+"Z" }

    except HTTPException:
        db.rollback()
        raise

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Lỗi hệ thống"
        )