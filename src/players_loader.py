import http.client
import json
import os
import pandas as pd
from dotenv import load_dotenv
from src.database import get_supabase_client

# Cargar variables de entorno
load_dotenv()
API_KEY = os.environ.get("RAPIDAPI_KEY")

# IDs de ligas en API-Football
LIGAS_IDS = {
    140: "La Liga (España)",
    39: "Premier League (UK)",
    135: "Serie A (Italia)",
    78: "Bundesliga (Alemania)",
    61: "Ligue 1 (Francia)"
}

# --- CAMBIO IMPORTANTE ---
# Estamos en Diciembre 2025 -> Temporada 25/26 -> El ID es 2025
TEMPORADA = 2025 

def descargar_goleadores():
    if not API_KEY:
        print("❌ Error: No encuentro RAPIDAPI_KEY en el archivo .env")
        return

    supabase = get_supabase_client()
    conn = http.client.HTTPSConnection("api-football-v1.p.rapidapi.com")
    
    headers = {
        'x-rapidapi-key': API_KEY,
        'x-rapidapi-host': "api-football-v1.p.rapidapi.com"
    }

    print(f"--- ⚽ DESCARGANDO GOLEADORES (Temporada {TEMPORADA}) ---")

    for id_api, nombre_liga in LIGAS_IDS.items():
        print(f"📥 Buscando en: {nombre_liga}...")
        
        try:
            # Petición a la API
            conn.request("GET", f"/players/topscorers?season={TEMPORADA}&league={id_api}", headers=headers)
            res = conn.getresponse()
            data = json.loads(res.read().decode("utf-8"))

            # Verificamos si hay respuesta real
            if "response" in data and len(data['response']) > 0:
                lista_jugadores = []
                for item in data['response']:
                    player = item['player']
                    stats = item['statistics'][0]
                    
                    # Extraemos datos protegiendo contra valores nulos (None)
                    lista_jugadores.append({
                        "jugador_nombre": player['name'],
                        "equipo": stats['team']['name'],
                        "liga": nombre_liga,
                        "goles_total": stats['goals']['total'] or 0,
                        "partidos_jugados": stats['games']['appearences'] or 0,
                        "foto_url": player['photo']
                    })
                
                # 1. Borrar datos viejos de esa liga
                supabase.table('goleadores').delete().eq('liga', nombre_liga).execute()
                
                # 2. Insertar los nuevos
                supabase.table('goleadores').insert(lista_jugadores).execute()
                print(f"   ✅ ¡Éxito! Guardados {len(lista_jugadores)} jugadores.")
            
            else:
                # Si falla, imprimimos qué ha pasado para entenderlo
                print(f"   ⚠️ La API devolvió una lista vacía.")
                if "errors" in data and data["errors"]:
                    print(f"      ⛔ ERROR DE API: {data['errors']}")
                else:
                    print(f"      (Posiblemente la temporada {TEMPORADA} no esté disponible en el plan gratis aún. Prueba a cambiar TEMPORADA a 2024 en el código).")
                
        except Exception as e:
            print(f"   ❌ Error de conexión o código: {e}")

if __name__ == "__main__":
    descargar_goleadores()
