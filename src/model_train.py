import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split
from src.database import get_supabase_client
from src.feature_eng import agregar_estadisticas

def entrenar_modelo(liga_filtro=None):
    supabase = get_supabase_client()
    print(f"⚽ Entrenando IA para: {liga_filtro if liga_filtro else 'Todas las ligas'}")
    
    # 1. Obtener datos
    query = supabase.table('partidos_historicos').select("*")
    if liga_filtro and liga_filtro != "Todas":
        query = query.eq('liga', liga_filtro)
    
    response = query.execute()
    df = pd.DataFrame(response.data)
    
    if df.empty:
        return None, "No hay datos suficientes."

    # 2. Ingeniería de Características (Tu script anterior)
    df = agregar_estadisticas(df)
    
    # 3. Preparamos los datos para la IA
    # La IA no entiende texto como "Real Madrid", así que usamos solo números por ahora
    # Variables de entrada (X): Goles esperados no los tenemos aún, usamos rachas y localía
    # Como MVP, usaremos: [forma_local, forma_visitante] (calculadas en feature_eng)
    
    # NOTA: Para este ejemplo simple, vamos a crear columnas numéricas básicas
    # En el futuro, feature_eng.py hará esto mejor.
    df['es_local_ganador'] = df['resultado_final'].apply(lambda x: 1 if x == 'H' else 0)
    
    features = ['forma_ultimos_5'] # Aquí añadiremos más variables feature_eng luego
    target = 'resultado_final'     # Queremos predecir H, D, A
    
    # Limpiamos nulos
    df = df.dropna()
    
    # Separamos X (Datos) e y (Objetivo)
    # TRUCO: Para la demo, usaremos las cuotas o tiros si existen, si no, solo la forma
	# Separamos X (Datos) e y (Objetivo)
    # AÑADIMOS 'h2h_puntos' A LA LISTA DE VARIABLES
    cols_entrenamiento = ['tiros_local', 'tiros_visitante', 'forma_ultimos_5', 'h2h_puntos']
    # Asegurar que existen en el DF
    cols_finales = [c for c in cols_entrenamiento if c in df.columns]
    
    X = df[cols_finales]
    y = df[target]
    
    # 4. Dividir en Entrenamiento (80%) y Test (20%)
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # 5. Entrenar Random Forest
    modelo = RandomForestClassifier(n_estimators=50, random_state=42)
    modelo.fit(X_train, y_train)
    
    # 6. Evaluar
    predicciones = modelo.predict(X_test)
    precision = accuracy_score(y_test, predicciones)
    
    reporte = f"🎯 Precisión del Modelo: {precision:.2%}\n"
    reporte += f"Variables usadas: {cols_finales}"
    
    return modelo, reporte
