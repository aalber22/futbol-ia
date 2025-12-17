import pandas as pd
import requests
import io
from src.database import get_supabase_client

# Temporadas a descargar
TEMPORADAS = ["2324", "2425", "2526"]

LIGAS = {
    "SP1": "La Liga (España)",
    "E0": "Premier League (UK)",
    "D1": "Bundesliga (Alemania)",
    "I1": "Serie A (Italia)",
    "F1": "Ligue 1 (Francia)",
    "P1": "Liga NOS (Portugal)"
}

def limpiar_y_subir():
    supabase = get_supabase_client()
    print("--- 🚀 ACTUALIZANDO BASE DE DATOS MULTIMERCADO ---")

    for temporada in TEMPORADAS:
        for codigo, nombre_liga in LIGAS.items():
            url = f"https://www.football-data.co.uk/mmz4281/{temporada}/{codigo}.csv"
            print(f"📥 Procesando: {nombre_liga} ({temporada})...")
            
            try:
                r = requests.get(url)
                if r.status_code != 200: continue
                
                df = pd.read_csv(io.StringIO(r.content.decode('utf-8', errors='ignore')))
                df = df.dropna(subset=['Date', 'HomeTeam', 'AwayTeam', 'FTR'])
                
                # --- CÁLCULO DE TARJETAS (Amarillas + Rojas) ---
                # A veces las rojas vienen vacías, rellenamos con 0
                if 'HY' in df.columns and 'HR' in df.columns:
                    df['tarjetas_local'] = df['HY'].fillna(0) + df['HR'].fillna(0)
                    df['tarjetas_visitante'] = df['AY'].fillna(0) + df['AR'].fillna(0)
                else:
                    df['tarjetas_local'] = 0
                    df['tarjetas_visitante'] = 0

                # Mapeo de columnas CSV -> Base de Datos
                columnas = {
                    'Date': 'fecha',
                    'HomeTeam': 'equipo_local',
                    'AwayTeam': 'equipo_visitante',
                    'FTHG': 'goles_local',
                    'FTAG': 'goles_visitante',
                    'HS': 'tiros_local',
                    'AS': 'tiros_visitante',
                    'HC': 'corners_local',      
                    'AC': 'corners_visitante',  
                    'FTR': 'resultado_final'
                    # Las tarjetas ya las renombramos arriba
                }
                
                # Filtrar y renombrar
                cols_ok = [c for c in columnas.keys() if c in df.columns] + ['tarjetas_local', 'tarjetas_visitante']
                # Aseguramos que existan en el DF antes de seleccionar
                cols_finales = [c for c in cols_ok if c in df.columns]
                
                df = df[cols_finales].rename(columns=columnas)
                df['liga'] = nombre_liga
                df['fecha'] = pd.to_datetime(df['fecha'], dayfirst=True).dt.strftime('%Y-%m-%d')
                
                # Subida a Supabase
                registros = df.to_dict(orient='records')
                
                # Subimos de 100 en 100
                for i in range(0, len(registros), 100):
                    supabase.table('partidos_historicos').insert(registros[i:i+100]).execute()
                
            except Exception as e:
                print(f"⚠️ Nota en {nombre_liga}: {e}")

if __name__ == "__main__":
    limpiar_y_subir()
