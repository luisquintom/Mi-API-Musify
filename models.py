from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from database import Base

class Usuario(Base):
    __tablename__ = "usuarios"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(100))
    email = Column(String(100), unique=True, index=True)
    password = Column(String(255))
    
    # Esto le dice a Python: "Este usuario tiene una lista de canciones favoritas"
    canciones = relationship("Cancion", back_populates="owner")

class Cancion(Base):
    __tablename__ = "canciones"

    id = Column(Integer, primary_key=True, index=True)
    titulo = Column(String(100))
    artista = Column(String(100))
    
    
    owner_id = Column(Integer, ForeignKey("usuarios.id"))
    
    owner = relationship("Usuario", back_populates="canciones")