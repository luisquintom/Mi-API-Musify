import httpx
import base64

# ---  ---

CLIENT_ID = "5d4f718f342d4fa09b42e4e302980b7d"
CLIENT_SECRET = "c54515e780124752824fc679397a916d"

class SpotifyClient:
    def __init__(self):
        self.token_url = "https://accounts.spotify.com/api/token"
        self.search_url = "https://api.spotify.com/v1/search"
    
    def obtener_token(self):
        # 1. Codificamos las credenciales en Base64
        creds = f"{CLIENT_ID}:{CLIENT_SECRET}"
        creds_b64 = base64.b64encode(creds.encode()).decode()
        
        headers = {
            "Authorization": f"Basic {creds_b64}",
            "Content-Type": "application/x-www-form-urlencoded"
        }
        data = {"grant_type": "client_credentials"}
        
        # 2. Hacemos la petición para obtener el token
        with httpx.Client() as client:
            response = client.post(self.token_url, headers=headers, data=data)
            response.raise_for_status() # Lanza error si falló
            return response.json()["access_token"]

    def buscar_cancion(self, consulta: str):
        token = self.obtener_token() # Obtenemos un token fresco
        
        headers = {"Authorization": f"Bearer {token}"}
        params = {
            "q": consulta, # Lo que escribe el usuario 
            "type": "track",
            "limit": 5 # Traer solo 5 resultados
        }
        
        with httpx.Client() as client:
            response = client.get(self.search_url, headers=headers, params=params)
            if response.status_code != 200:
                return None
            return response.json()
        
# .....

    def obtener_info_artista(self, nombre_artista: str):
        token = self.obtener_token()
        headers = {"Authorization": f"Bearer {token}"}
        
        # Buscamos específicamente un ARTISTA
        params = {
            "q": nombre_artista,
            "type": "artist",
            "limit": 1 # Solo queremos el mejor resultado
        }
        
        with httpx.Client() as client:
            response = client.get(self.search_url, headers=headers, params=params)
            if response.status_code != 200:
                return None
            
            data = response.json()
            items = data.get("artists", {}).get("items", [])
            
            if not items:
                return None
            
            # Extraemos los datos del artista
            artista_data = items[0]
            return {
                "nombre": artista_data["name"],
                "popularidad": artista_data["popularity"], # Del 0 al 100
                "generos": artista_data["genres"],
                # Spotify da varias imágenes
                "imagen": artista_data["images"][0]["url"] if artista_data["images"] else None,
                "url_spotify": artista_data["external_urls"]["spotify"]
            }        