
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field
from typing import Optional

app = FastAPI(title="API de Productos")

# --- Datos en memoria ---------------------------------------------------

productos = [
    {"id": 1, "nombre": "Teclado mecánico", "categoria": "Periféricos", "precio": 45.90, "stock": 30},
    {"id": 2, "nombre": "Ratón inalámbrico", "categoria": "Periféricos", "precio": 19.99, "stock": 50},
    {"id": 3, "nombre": "Monitor 24\"", "categoria": "Pantallas", "precio": 139.00, "stock": 15},
    {"id": 4, "nombre": "Monitor 27\"", "categoria": "Pantallas", "precio": 199.50, "stock": 10},
    {"id": 5, "nombre": "Auriculares", "categoria": "Audio", "precio": 29.99, "stock": 40},
    {"id": 6, "nombre": "Altavoces", "categoria": "Audio", "precio": 34.50, "stock": 20},
    {"id": 7, "nombre": "Webcam HD", "categoria": "Periféricos", "precio": 25.00, "stock": 25},
    {"id": 8, "nombre": "Disco SSD 500GB", "categoria": "Almacenamiento", "precio": 55.00, "stock": 35},
    {"id": 9, "nombre": "Disco SSD 1TB", "categoria": "Almacenamiento", "precio": 89.90, "stock": 18},
    {"id": 10, "nombre": "Impresora láser", "categoria": "Impresión", "precio": 149.00, "stock": 8},
    {"id": 11, "nombre": "Tableta gráfica", "categoria": "Periféricos", "precio": 69.00, "stock": 12},
    {"id": 12, "nombre": "Silla de oficina", "categoria": "Mobiliario", "precio": 120.00, "stock": 6},
]


# --- Esquema Pydantic ----------------------------------------------------

class Producto(BaseModel):
    nombre: str = Field(min_length=1)
    categoria: str = Field(min_length=1)
    precio: float = Field(gt=0, description="El precio debe ser mayor que 0")
    stock: int = Field(ge=0, description="El stock no puede ser negativo")


# --- Endpoints -------------------------------------------------------------

@app.get("/")
def inicio():
    return {
        "mensaje": "Bienvenido a la API de Productos",
        "total_productos": len(productos),
        "documentacion": "/docs",
    }


@app.get("/productos")
def listar_productos(
    categoria: Optional[str] = None,
    skip: int = Query(0, ge=0, description="Productos a saltar"),
    limit: int = Query(5, ge=1, le=100, description="Máximo de productos por página"),
):
    resultado = productos
    if categoria:
        resultado = [p for p in productos if p["categoria"].lower() == categoria.lower()]
    return resultado[skip : skip + limit]


@app.get("/productos/{producto_id}")
def obtener_producto(producto_id: int):
    for p in productos:
        if p["id"] == producto_id:
            return p
    raise HTTPException(status_code=404, detail="Producto no encontrado")


@app.post("/productos", status_code=201)
def crear_producto(producto: Producto):
    nuevo_id = max((p["id"] for p in productos), default=0) + 1
    nuevo_producto = {"id": nuevo_id, **producto.model_dump()}
    productos.append(nuevo_producto)
    return nuevo_producto


@app.delete("/productos/{producto_id}")
def eliminar_producto(producto_id: int):
    for p in productos:
        if p["id"] == producto_id:
            productos.remove(p)
            return {"mensaje": f"Producto {producto_id} eliminado"}
    raise HTTPException(status_code=404, detail="Producto no encontrado")
