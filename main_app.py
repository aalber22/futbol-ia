import streamlit as st
import pandas as pd
import numpy as np
import math
import plotly.graph_objects as go  # <--- NUEVA LIBRERÍA PARA GRÁFICOS
from src.database import get_supabase_client
from src.predict import predecir_partido

# ==============================================================================
# 1. CONFIGURACIÓN VISUAL (ESTÉTICA PRO - GLASSMORPHISM)
# ==============================================================================
st.set_page_config(
    page_title="Fútbol IA - Pro Dashboard",
    page_icon="⚽",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS AVANZADO
st.markdown("""
    <style>
    .stApp { background-color: #0b0c10; color: #c5c6c7; }
    
    /* Tarjetas Glassmorphism */
    .glass-card {
        background: rgba(31, 40, 51, 0.7);
        border-radius: 12px;
        box-shadow: 0 4px 30px rgba(0, 0, 0, 0.5);
        backdrop-filter: blur(5px);
        -webkit-backdrop-filter: blur(5px);
        border: 1px solid rgba(102, 252, 241, 0.1);
        padding: 15px;
        text-align: center;
        margin-bottom: 15px;
        transition: transform 0.2s;
    }
    .glass-card:hover { border: 1px solid rgba(102, 252, 241, 0.4); }

    /* Tipografía */
    .big-stat { font-size: 24px; font-weight: 800; color: #66fcf1; }
    .label-stat { font-size: 14px; text-transform: uppercase; font-weight: bold; color: #fff; margin-bottom: 5px; }
    .quota-box { background-color: rgba(0,0,0,0.3); border-radius: 4px; padding: 2px 8px; color: #ffeb3b; font-weight: bold; font-size: 13px; display: inline-block; margin-top: 5px; }
    
    /* Barras */
    .stProgress > div > div > div > div { background-image: linear-gradient(to right, #45a29e, #66fcf1); }
    h1, h2, h3 { color: white !important; }
    </style>
""", unsafe_allow_html=True)

# ==============================================================================
# 2. MOTOR MATEMÁTICO
# ==============================================================================
def calcular_probabilidad_poisson(media, linea, tipo='over'):
    if media == 0: return 0.0
    prob_acumulada = 0
    for k in range(int(linea) + 1):
        prob = (math.exp(-media) * (media ** k)) / math.factorial(k)
        prob_acumulada += prob
    
    if tipo == 'over': return (1 - prob_acumulada) * 100
    else: return prob_acumulada * 100

def tarjeta_linea(titulo, probabilidad):
    cuota = 100 / probabilidad if probabilidad > 0 else 0
    if probabilidad > 65: color_val = "#66fcf1"
    elif probabilidad > 40: color_val = "#ffeb3b"
    else: color_val = "#ff5252"

    return f"""
    <div class="glass-card">
        <div class="label-stat">{titulo}</div>
        <div class="big-stat" style="color: {color_val};">{probabilidad:.1f}%</div>
        <div class="quota-box">Cuota: {cuota:.2f}</div>
    </div>
    """

# ==============================================================================
# 3. INTERFAZ
# ==============================================================================
st.sidebar.image("https://cdn-icons-png.flaticon.com/512/2503/2503509.png", width=80)
st.sidebar.header("Navegación")
menu = st.sidebar.radio("Ir a:", ["🔮 Predicción Pro", "⚙️ Panel de Control"])

st.sidebar.markdown("---")
st.sidebar.header("Competición")
liga_seleccionada = st.sidebar.selectbox("Selecciona la Liga:", ["La Liga (España)", "Premier League (UK)", "Bundesliga (Alemania)", "Serie A (Italia)", "Ligue 1 (Francia)", "Liga NOS (Portugal)"])

try:
    supabase = get_supabase_client()
except Exception as e:
    st.error(f"Error crítico de conexión: {e}")
    st.stop()

if menu == "🔮 Predicción Pro":
    st.markdown(f"<h2 style='border-bottom: 2px solid #66fcf1; padding-bottom: 10px;'>Pronóstico Avanzado: {liga_seleccionada}</h2>", unsafe_allow_html=True)
    
    try:
        res = supabase.table('partidos_historicos').select('equipo_local').eq('liga', liga_seleccionada).execute()
        df_equipos = pd.DataFrame(res.data)
        
        if df_equipos.empty:
            st.warning("⚠️ No hay datos. Ve al Panel de Control.")
        else:
            lista_equipos = sorted(df_equipos['equipo_local'].unique())
            c1, c2, c3 = st.columns([1, 0.2, 1])
            with c1: local = st.selectbox("🏠 LOCAL", lista_equipos, index=0)
            with c2: st.markdown("<h1 style='text-align: center; color: #66fcf1;'>VS</h1>", unsafe_allow_html=True)
            with c3:
                idx_vis = 1 if len(lista_equipos) > 1 else 0
                visitante = st.selectbox("✈️ VISITANTE", lista_equipos, index=idx_vis)
            
            if st.button("🚀 EJECUTAR IA MULTILÍNEA", type="primary", use_container_width=True):
                if local == visitante:
                    st.error("Selecciona equipos diferentes.")
                else:
                    with st.spinner("🧠 Generando gráficos y probabilidades..."):
                        resultado, error = predecir_partido(None, local, visitante, liga_seleccionada)
                        
                        if error:
                            st.error(f"Error: {error}")
                        else:
                            stats = resultado['stats']
                            ganador = resultado['ganador']
                            st.info(f"🔥 **Tendencia Principal:** El análisis de xG favorece a **{ganador}**")

                            # Pestañas
                            tab_goles, tab_corners, tab_tarjetas, tab_grafico = st.tabs(["⚽ GOLES", "🚩 CÓRNERS", "🟨 TARJETAS", "📊 COMPARATIVA"])
                            
                            # TAB 1: GOLES
                            with tab_goles:
                                media_goles = stats['goles']['total']
                                cg1, cg2, cg3 = st.columns(3)
                                with cg1:
                                    prob = calcular_probabilidad_poisson(media_goles, 1.5)
                                    st.markdown(tarjeta_linea("Más de 1.5 Goles", prob), unsafe_allow_html=True)
                                    st.progress(prob/100)
                                with cg2:
                                    prob = calcular_probabilidad_poisson(media_goles, 2.5)
                                    st.markdown(tarjeta_linea("Más de 2.5 Goles", prob), unsafe_allow_html=True)
                                    st.progress(prob/100)
                                with cg3:
                                    prob = calcular_probabilidad_poisson(media_goles, 3.5)
                                    st.markdown(tarjeta_linea("Más de 3.5 Goles", prob), unsafe_allow_html=True)
                                    st.progress(prob/100)
                                st.divider()
                                cb1, cb2 = st.columns(2)
                                with cb1:
                                    prob_btts = (1 - math.exp(-stats['goles']['local'])) * (1 - math.exp(-stats['goles']['visitante'])) * 100
                                    st.markdown(tarjeta_linea("Ambos Marcan (Sí)", prob_btts), unsafe_allow_html=True)
                                    st.progress(prob_btts/100)
                                with cb2:
                                    prob_gol_local = (1 - math.exp(-stats['goles']['local'])) * 100
                                    st.markdown(tarjeta_linea(f"{local} marca +0.5", prob_gol_local), unsafe_allow_html=True)
                                    st.progress(prob_gol_local/100)

                            # TAB 2: CÓRNERS
                            with tab_corners:
                                media_corners = stats['corners']['total']
                                st.markdown(f"### Proyección: {media_corners} Córners")
                                cc1, cc2, cc3, cc4 = st.columns(4)
                                lines = [8.5, 9.5, 10.5, 11.5]
                                for i, col in enumerate([cc1, cc2, cc3, cc4]):
                                    linea = lines[i]
                                    prob = calcular_probabilidad_poisson(media_corners, linea)
                                    with col:
                                        st.markdown(tarjeta_linea(f"+{linea}", prob), unsafe_allow_html=True)
                                        st.progress(prob/100)

                            # TAB 3: TARJETAS
                            with tab_tarjetas:
                                media_cards = stats['tarjetas']['total']
                                st.markdown(f"### Disciplina Esperada: {media_cards} Pts")
                                ct1, ct2, ct3 = st.columns(3)
                                lines_c = [3.5, 4.5, 5.5]
                                for i, col in enumerate([ct1, ct2, ct3]):
                                    linea = lines_c[i]
                                    prob = calcular_probabilidad_poisson(media_cards, linea)
                                    with col:
                                        st.markdown(tarjeta_linea(f"+{linea} Tarjetas", prob), unsafe_allow_html=True)
                                        st.progress(prob/100)

                            # =================================================
                            # TAB 4: GRÁFICO VISUAL (ANTES "DATOS")
                            # =================================================
                            with tab_grafico:
                                st.markdown("### 🆚 Comparativa Directa de Rendimiento")
                                
                                # Datos para el gráfico
                                categorias = ['Goles Esp. (xG)', 'Córners', 'Tiros', 'Tarjetas']
                                
                                val_local = [
                                    stats['goles']['local'],
                                    stats['corners']['local'],
                                    stats['tiros']['local'],
                                    stats['tarjetas']['local']
                                ]
                                
                                val_visit = [
                                    stats['goles']['visitante'],
                                    stats['corners']['visitante'],
                                    stats['tiros']['visitante'],
                                    stats['tarjetas']['visitante']
                                ]

                                # Crear Gráfico de Barras con Plotly
                                fig = go.Figure(data=[
                                    go.Bar(name=local, x=categorias, y=val_local, marker_color='#66fcf1'),
                                    go.Bar(name=visitante, x=categorias, y=val_visit, marker_color='#ff99cc')
                                ])
                                
                                # Estilo "Cyberpunk" para el gráfico
                                fig.update_layout(
                                    barmode='group',
                                    paper_bgcolor='rgba(0,0,0,0)',
                                    plot_bgcolor='rgba(0,0,0,0)',
                                    font=dict(color='white'),
                                    legend=dict(
                                        orientation="h",
                                        yanchor="bottom",
                                        y=1.02,
                                        xanchor="right",
                                        x=1
                                    ),
                                    margin=dict(l=20, r=20, t=30, b=20)
                                )
                                
                                st.plotly_chart(fig, use_container_width=True)
                                
                                st.caption("Gráfico generado con datos promedio de la temporada actual.")

    except Exception as e:
        st.error(f"Error cargando equipos: {e}")

elif menu == "⚙️ Panel de Control":
    st.subheader("⚙️ Estado de la Base de Datos")
    try:
        res = supabase.table('partidos_historicos').select("*").eq('liga', liga_seleccionada).order('fecha', desc=True).limit(10).execute()
        st.dataframe(pd.DataFrame(res.data), use_container_width=True)
    except Exception as e:
        st.error(f"Error: {e}")
