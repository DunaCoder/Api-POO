from typing import List, Optional
from pydantic import BaseModel
from fastapi import FastAPI
import os

app = FastAPI()

origins = os.getenv("ALLOWED_ORIGINS", "http://localhost:3000").split(",")


class Item(BaseModel):
    id: int
    nombre: str 
    description: Optional[str] = None

class ItemCreate(BaseModel):
    nombre: str 
    description: Optional[str] = None
DB_FILE = "db.json"

class GestorProductos:

    def __init__(self, db_file: str):
        self.db_file = db_file
        self.data: List[Item] = self.load_data()

    def load_data(self) -> List[Item]:
        try:
            with open(self.db_file, "r") as f:
                import json
                items = json.load(f)
                return [Item(**item) for item in items]
        except FileNotFoundError:
            return []
    def save_data(self):
        with open(self.db_file, "w") as f:
            import json
            json.dump([item.dict() for item in self.data], f)
    
    # metodos CRUD

    def obtener_todos(self) -> List[Item]:
        return self.data
    def obtener_por_id(self, item_id: int) -> Optional[Item]:
        for item in self.data:
            if item.id == item_id:
                return item
        return None
    
    def crear(self, item_create: ItemCreate) -> Item:
        new_id = max([item.id for item in self.data], default=0) + 1
        new_item = Item(id=new_id, **item_create.dict())
        self.data.append(new_item)
        self.save_data()
        return new_item
    
    def actualizar(self, item_id: int, item_update: ItemCreate) -> Optional[Item]:
        item = self.obtener_por_id(item_id)
        if item:
            item.name = item_update.name
            item.description = item_update.description
            self.save_data()
            return item
        return None
    
    def eliminar(self, item_id: int) -> bool:
        item = self.obtener_por_id(item_id)
        if item:
            self.data.remove(item)
            self.save_data()
            return True
        return False
    
@app.get("/", include_in_schema=False)
def root():
    return {"message": "Bienvenido a la API de productos"}

@app.get("/productos", response_model=List[Item])
def obtener_productos():
    gestor = GestorProductos(DB_FILE)
    return gestor.obtener_todos()

# @app.post("/productos", response_model=Item)
# def crear_producto(item_create: ItemCreate):
#     gestor = GestorProductos(DB_FILE)
#     return gestor.crear(item_create)
