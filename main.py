import warnings
warnings.filterwarnings("ignore", category=UserWarning)

import os
import httpx
from fastapi import FastAPI, HTTPException, Depends, Security
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from typing import Optional
from dotenv import load_dotenv

load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

if not SUPABASE_URL or not SUPABASE_KEY:
    raise ValueError("Error: No se encontraron las credenciales en el archivo .env")

# --- CONFIGURACIÓN DE SEGURIDAD (BOTÓN AUTHORIZE) ---
security = HTTPBearer()

# Definimos la configuración de FastAPI con Swagger personalizado
app = FastAPI(
    title="SaaS Climatizar API", 
    version="1.0",
    description="API protegida con JWT y RLS."
)

# Función para obtener el token desde el botón "Authorize" de Swagger
def get_current_token(credentials: HTTPAuthorizationCredentials = Security(security)):
    return credentials.credentials

# Headers base sin el token (el token se inyectará en cada ruta)
HEADERS_BASE = {
    "apikey": SUPABASE_KEY,
    "Content-Type": "application/json",
    "Prefer": "return=representation"
}

# --- MODELOS DE VALIDACIÓN ---
# (Tus modelos actuales se mantienen igual)
class ClienteCreate(BaseModel):
    nombre: str
    nit_cedula: Optional[str] = None
    telefono: Optional[str] = None
    direccion: Optional[str] = None
    ciudad: Optional[str] = "Villavicencio"

class UserAuth(BaseModel):
    email: str
    password: str

class EquipoCreate(BaseModel):
    cliente_id: int
    tipo: str
    marca: Optional[str] = None
    modelo: Optional[str] = None
    capacidad_btu: Optional[str] = None
    ubicacion_en_local: Optional[str] = None

class ServicioCreate(BaseModel):
    equipo_id: int
    tipo_servicio: str
    diagnostico: Optional[str] = None
    trabajo_realizado: Optional[str] = None
    observaciones: Optional[str] = None
    proximo_mantenimiento: Optional[str] = None

# --- RUTAS ---

@app.get("/clientes")
def obtener_clientes(token: str = Depends(get_current_token)):
    headers = {**HEADERS_BASE, "Authorization": f"Bearer {token}"}
    with httpx.Client() as client:
        respuesta = client.get(f"{SUPABASE_URL}/rest/v1/clientes?select=*", headers=headers)
        if respuesta.status_code != 200:
            raise HTTPException(status_code=respuesta.status_code, detail=respuesta.text)
        return {"data": respuesta.json()}

@app.post("/clientes")
def crear_cliente(cliente: ClienteCreate, token: str = Depends(get_current_token)):
    headers = {**HEADERS_BASE, "Authorization": f"Bearer {token}"}
    with httpx.Client() as client:
        respuesta = client.post(f"{SUPABASE_URL}/rest/v1/clientes", headers=headers, json=cliente.model_dump())
        if respuesta.status_code != 201:
            raise HTTPException(status_code=respuesta.status_code, detail=respuesta.text)
        return {"mensaje": "Cliente creado", "data": respuesta.json()}

# [IMPLEMENTA EL MISMO PATRÓN PARA EQUIPOS Y SERVICIOS USANDO `token: str = Depends(get_current_token)`]

# --- RUTAS DE AUTENTICACIÓN (NO REQUIEREN TOKEN) ---
@app.post("/auth/register")
def registrar_usuario(auth: UserAuth):
    url_auth = f"{SUPABASE_URL}/auth/v1/signup"
    with httpx.Client() as client:
        respuesta = client.post(url_auth, headers=HEADERS_BASE, json={"email": auth.email, "password": auth.password})
        if respuesta.status_code != 200:
            raise HTTPException(status_code=respuesta.status_code, detail=respuesta.text)
        return {"mensaje": "Usuario registrado", "user_data": respuesta.json()}

@app.post("/auth/login")
def iniciar_sesion(auth: UserAuth):
    url_auth = f"{SUPABASE_URL}/auth/v1/token?grant_type=password"
    with httpx.Client() as client:
        respuesta = client.post(url_auth, headers=HEADERS_BASE, json={"email": auth.email, "password": auth.password})
        if respuesta.status_code != 200:
            raise HTTPException(status_code=respuesta.status_code, detail=respuesta.text)
        return respuesta.json()