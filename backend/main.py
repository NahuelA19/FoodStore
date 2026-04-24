from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.core.database import create_db_and_tables

# routers modulares
from app.modules.categorias.router import router as router_categorias
from app.modules.ingredientes.router import router as router_ingredientes
from app.modules.productos.router import router as router_productos

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Crea las tablas en la base de datos en caso de que no existan previamente
    create_db_and_tables()
    yield

app = FastAPI(
    title="Food Store",
    description="Parcial 1",
    version="1.0.0",
    lifespan=lifespan
)

# Configuración de CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Las rutas de cada modulo: 

app.include_router(router_categorias)
app.include_router(router_ingredientes)
app.include_router(router_productos)


##--------Opcional ---------------------    
# Manejador de errores de validación (Pydantic)
# Lo uso para traducir los mensajes automáticos de FastAPI que vienen en inglés por defecto
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    errors = []
    for error in exc.errors():
        # Extraigo el tipo de error y el mensaje original
        err_type = error.get("type")
        message = error.get("msg")
        
        # Mapeo manual de los errores más comunes para que el frontend los muestre en español
        if err_type == "missing":
            message = "Este campo es obligatorio"
        elif err_type == "string_too_long":
            # Busco el límite en el contexto (puede ser limit_value o max_length según la versión)
            ctx = error.get("ctx", {})
            limit = ctx.get("limit_value") or ctx.get("max_length") or 150
            message = f"El texto es demasiado largo (máximo {limit} caracteres)"
        elif "greater_than_equal" in err_type:
            limit = error.get("ctx", {}).get("limit_value")
            message = f"El valor debe ser mayor o igual a {limit}"
        elif err_type == "value_error.decimal.not_finite":
            message = "El formato del número no es válido"

        errors.append({
            "loc": error.get("loc"),
            "msg": message,
            "type": err_type
        })
    
    # Devuelvo la misma estructura 422 que espera FastAPI pero con los mensajes traducidos
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={"detail": errors}
    )

@app.get("/")
def read_root():
    return {"message": "Bienvenido a Food Store API"}
