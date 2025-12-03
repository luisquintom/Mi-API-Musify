from pydantic import BaseModel
from typing import List, Optional

# --- ESQUEMAS DE CANCIONES ---
class CancionBase(BaseModel):
    titulo: str
    artista: str

class CancionCreate(CancionBase):
    pass

class CancionResponse(CancionBase):
    id: int
    owner_id: int
    
    class Config:
        from_attributes = True

# --- ESQUEMAS DE USUARIOS ---
class UsuarioBase(BaseModel):
    nombre: str
    email: str

class UsuarioCreate(UsuarioBase):
    password: str

class UsuarioResponse(UsuarioBase):
    id: int
    canciones: List[CancionResponse] = [] 
    
    class Config:
        from_attributes = True
