import pandas as pd
import numpy as np
from src.database import get_supabase_client

def predecir_partido(modelo, local, visitante, liga):
    supabase = get_supabase_client()
    
    # 1. Traer datos históricos
    res = supabase.table('partidos_historicos').select("*").eq('liga', liga).execute()
    df = pd.DataFrame(res.data)
    
    if df.empty: return None, "No hay datos cargados en la base de datos."
    
    # 2. CALCULAR PROMEDIOS (Goles, Córners, Tarjetas)
    stats = {}
    metricas = [
        ('goles', 'goles_local', 'goles_visitante'),
        ('corners', 'corners_local', 'corners_visitante'),
        ('tarjetas', 'tarjetas_local', 'tarjetas_visitante'),
        ('tiros', 'tiros_local', 'tiros_visitante')
    ]
    
    # Filtramos últimos 5 partidos de cada equipo para la 'forma reciente'
    def get_promedio(equipo, col_casa, col_fuera, es_local_match):
        # Buscamos partidos donde jugó el equipo
        partidos = df[(df['equipo_local'] == equipo) | (df['equipo_visitante'] == equipo)].sort_values('fecha', ascending=False).head(5)
        if partidos.empty: return 0
        
        suma = 0
        for _, row in partidos.iterrows():
            if row['equipo_local'] == equipo:
                suma += row.get(col_casa, 0) # Si jugó en casa, usamos columna local
            else:
                suma += row.get(col_fuera, 0) # Si jugó fuera, usamos columna visitante
        return suma / len(partidos)

    for nombre, col_L, col_V in metricas:
        # Cuánto suele hacer el Local
        media_local = get_promedio(local, col_L, col_V, True)
        # Cuánto suele hacer el Visitante
        media_visitante = get_promedio(visitante, col_L, col_V, False)
        
        stats[nombre] = {
            'local': round(media_local, 1),
            'visitante': round(media_visitante, 1),
            'total': round(media_local + media_visitante, 1)
        }

    # 3. Datos para el modelo de Ganador (Rachas H2H)
    # (Aquí simplificamos para mostrar solo stats, o puedes integrar tu modelo anterior)
    # Para este paso, devolvemos un ganador basado en goles esperados simple
    ganador_calc = "Local" if stats['goles']['local'] > stats['goles']['visitante'] else "Visitante"
    
    return {
        'ganador': ganador_calc, 
        'prob_local': 0, 'prob_empate': 0, 'prob_visitante': 0, # Placeholder
        'stats': stats,
        'forma_local': 0, 'forma_visitante': 0, 'h2h_dato': 0
    }, None
