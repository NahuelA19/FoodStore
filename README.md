#  Food Store - Entrega del primer parcial - COM3 - Agustin Nahuel Aciar

## Enlace del video presentacion

https://www.youtube.com/watch?v=_usjJKQzkTk



## Stack Tecnológico

### Backend
- **FastAPI**
- **SQLModel / SQLAlchemy**
- **Generic Repository** y **Unit of Work**

### Frontend
- **React + TypeScript (Vite)** 
- **TanStack Query (React Query)**
- **TanStack Table**

---

## Como levantar el proyecto

### 1. Requisitos Previos
- Tener  Node.js.
- Tener Python 3.10 o una version superior.
- Tener PostgreSQL corriendo con una base de datos creada que se llame `food_store`.

### 2. Levantar el Backend

Abrí una terminal en la carpeta raíz y entrá al backend:

```bash
cd backend

# Crear el entorno virtual
python3 -m venv .venv

# Activar el entorno virtual (Mac/Linux)
source .venv/bin/activate
# (En Windows sería: .venv\Scripts\activate)

# Instalar dependencias
pip install -r requirements.txt

# Iniciar el servidor
fastapi dev main.py
```
El backend quedará levantado en `http://localhost:8000`. La documentación de Swagger la podés ver en `http://localhost:8000/docs`.

### 3. Levantar el Frontend

En otra terminal, entrá a la carpeta del frontend:

```bash
cd frontend

# Instalar dependencias (yo usé pnpm)
pnpm install

# Iniciar el entorno de desarrollo
pnpm run dev
```
El frontend estará corriendo en `http://localhost:5173`.


