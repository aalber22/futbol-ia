import pandas as pd

def calcular_puntos_partido(resultado, es_local):
    if resultado == 'D': return 1
    if resultado == 'H' and es_local: return 3
    if resultado == 'A' and not es_local: return 3
    return 0

def calcular_h2h_historico(df_pasado, equipo_A, equipo_B):
    """
    Busca los enfrentamientos previos entre A y B y calcula 
    cuántos puntos ha sacado A contra B en los últimos 3 partidos.
    """
    # Filtramos partidos entre ellos dos
    enfrentamientos = df_pasado[
        ((df_pasado['equipo_local'] == equipo_A) & (df_pasado['equipo_visitante'] == equipo_B)) |
        ((df_pasado['equipo_local'] == equipo_B) & (df_pasado['equipo_visitante'] == equipo_A))
    ].sort_values('fecha')
    
    # Tomamos los últimos 3
    ultimos_3 = enfrentamientos.tail(3)
    
    puntos_A = 0
    for _, row in ultimos_3.iterrows():
        # Calculamos si A ganó, empató o perdió ese partido específico
        es_local_A = (row['equipo_local'] == equipo_A)
        puntos_A += calcular_puntos_partido(row['resultado_final'], es_local_A)
        
    return puntos_A

def agregar_estadisticas(df):
    print("🧠 Calculando: Rachas + Enfrentamientos directos (H2H)...")
    
    df['fecha'] = pd.to_datetime(df['fecha'])
    df = df.sort_values('fecha')
    
    historial_puntos = {} # Para la racha individual
    
    col_forma_local = []
    col_h2h = []  # <--- NUEVA COLUMNA
    
    # Recorremos partido a partido
    for idx, row in df.iterrows():
        local = row['equipo_local']
        visitante = row['equipo_visitante']
        
        # 1. RACHA INDIVIDUAL (Lo que ya tenías)
        puntos_acumulados = historial_puntos.get(local, [])
        suma_puntos = sum(puntos_acumulados[-5:]) if puntos_acumulados else 0
        col_forma_local.append(suma_puntos)
        
        # 2. H2H (Lo nuevo): Miramos partidos ANTERIORES a esta fecha
        # (Esto es un poco lento, pero necesario para no hacer trampa)
        df_pasado = df.iloc[:idx] # Todos los partidos jugados antes de este
        pts_h2h = calcular_h2h_historico(df_pasado, local, visitante)
        col_h2h.append(pts_h2h)
        
        # Actualizar historial individual para la siguiente vuelta
        pts_local_hoy = calcular_puntos_partido(row['resultado_final'], True)
        pts_visitante_hoy = calcular_puntos_partido(row['resultado_final'], False)
        
        if local not in historial_puntos: historial_puntos[local] = []
        if visitante not in historial_puntos: historial_puntos[visitante] = []
        historial_puntos[local].append(pts_local_hoy)
        historial_puntos[visitante].append(pts_visitante_hoy)

    # Guardamos las columnas
    df['forma_ultimos_5'] = col_forma_local
    df['h2h_puntos'] = col_h2h # <--- NUEVA VARIABLE PARA LA IA
    
    return df.fillna(0)
