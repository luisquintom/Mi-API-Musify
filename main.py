from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
# spotify api
from spotify_client import SpotifyClient

# Importamos nuestros archivos
import models
import schemas
from database import engine, SessionLocal

# Creamos las tablas (si no existen)
models.Base.metadata.create_all(bind=engine)

app = FastAPI()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ---  CREAR USUARIO (Create) ---
@app.post("/usuarios/", response_model=schemas.UsuarioResponse)
def crear_usuario(usuario: schemas.UsuarioCreate, db: Session = Depends(get_db)):
    # Validar si el email ya existe (Manejo de Errores)
    db_usuario = db.query(models.Usuario).filter(models.Usuario.email == usuario.email).first()
    if db_usuario:
        raise HTTPException(status_code=400, detail="El email ya está registrado")
    
    # Crear el nuevo usuario
    nuevo_usuario = models.Usuario(
        nombre=usuario.nombre, 
        email=usuario.email, 
        password=usuario.password
    )
    
    db.add(nuevo_usuario)  # Agregamos a la sesión
    db.commit()            # Guardamos cambios en la BD
    db.refresh(nuevo_usuario) # Recargamos para obtener el ID generado
    return nuevo_usuario

# --- LEER USUARIOS (Read) ---
@app.get("/usuarios/", response_model=List[schemas.UsuarioResponse])
def leer_usuarios(skip: int = 0, limit: int = 10, db: Session = Depends(get_db)):
    usuarios = db.query(models.Usuario).offset(skip).limit(limit).all()
    return usuarios

# --- LEER UN SOLO USUARIO POR ID ---
@app.get("/usuarios/{usuario_id}", response_model=schemas.UsuarioResponse)
def leer_usuario(usuario_id: int, db: Session = Depends(get_db)):
    usuario = db.query(models.Usuario).filter(models.Usuario.id == usuario_id).first()
    if usuario is None:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    return usuario

# --- ACTUALIZAR USUARIO (Update) ---
@app.put("/usuarios/{usuario_id}", response_model=schemas.UsuarioResponse)
def actualizar_usuario(usuario_id: int, usuario_actualizado: schemas.UsuarioBase, db: Session = Depends(get_db)):
    db_usuario = db.query(models.Usuario).filter(models.Usuario.id == usuario_id).first()
    if db_usuario is None:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    
    # Actualizamos los campos
    db_usuario.nombre = usuario_actualizado.nombre
    db_usuario.email = usuario_actualizado.email
    
    db.commit()
    db.refresh(db_usuario)
    return db_usuario

# ---ELIMINAR USUARIO (Delete) ---
@app.delete("/usuarios/{usuario_id}")
def eliminar_usuario(usuario_id: int, db: Session = Depends(get_db)):
    db_usuario = db.query(models.Usuario).filter(models.Usuario.id == usuario_id).first()
    if db_usuario is None:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    
    db.delete(db_usuario)
    db.commit()
    return {"mensaje": "Usuario eliminado correctamente"}


# --- BUSCAR CANCIONES EN SPOTIFY ---
@app.get("/canciones/buscar")
def buscar_canciones(query: str):
    cliente = SpotifyClient()
    resultado = cliente.buscar_cancion(query)

    if not resultado or "tracks" not in resultado:
        raise HTTPException(status_code=404, detail="No se encontraron canciones")

    # Limpiamos la respuesta para que sea más fácil de leer
    canciones = []
    for item in resultado["tracks"]["items"]:
        cancion = {
            "titulo": item["name"],
            "artista": item["artists"][0]["name"],
            "album": item["album"]["name"],
            "url": item["external_urls"]["spotify"]
        }
        canciones.append(cancion)

    return canciones

# --- GUARDAR CANCIÓN FAVORITA ---
@app.post("/usuarios/{usuario_id}/canciones/", response_model=schemas.CancionResponse)
def crear_cancion_usuario(
    usuario_id: int, 
    cancion: schemas.CancionCreate, 
    db: Session = Depends(get_db)
):
    # 1. Verificar que el usuario existe
    db_usuario = db.query(models.Usuario).filter(models.Usuario.id == usuario_id).first()
    if db_usuario is None:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    
    # 2. Crear la canción vinculada a ese ID
    nueva_cancion = models.Cancion(**cancion.dict(), owner_id=usuario_id)
    
    db.add(nueva_cancion)
    db.commit()
    db.refresh(nueva_cancion)
    return nueva_cancion

# --- OBTENER INFORMACIÓN DE ARTISTAS FAVORITOS ---
@app.get("/usuarios/{usuario_id}/artistas_favoritos")
def ver_artistas_favoritos(usuario_id: int, db: Session = Depends(get_db)):
    # 1. Buscamos al usuario
    db_usuario = db.query(models.Usuario).filter(models.Usuario.id == usuario_id).first()
    if db_usuario is None:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    
    # 2. Obtenemos la lista de nombres de artistas de sus canciones guardadas
    nombres_artistas = set([cancion.artista for cancion in db_usuario.canciones])
    
    # 3. Consultamos a Spotify por cada artista
    cliente_spotify = SpotifyClient()
    info_artistas = []
    
    for nombre in nombres_artistas:
        datos = cliente_spotify.obtener_info_artista(nombre)
        if datos:
            info_artistas.append(datos)
        else:
            # Si no se encuentra en Spotify, ponemos al menos el nombre que teníamos
            info_artistas.append({"nombre": nombre, "detalle": "No encontrado en Spotify"})
            
    return {
        "usuario": db_usuario.nombre,
        "total_artistas": len(info_artistas),
        "artistas_detalles": info_artistas
    }