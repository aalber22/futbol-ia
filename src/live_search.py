from duckduckgo_search import DDGS
import requests
from bs4 import BeautifulSoup
import pandas as pd
import re

def buscar_datos_partido_online(local, visitante):
    print(f"--- 🌐 BUSCANDO EN INTERNET: {local} vs {visitante} ---")
    
    # 1. BUSCAR EL LINK DEL PARTIDO
    query = f"site:besoccer.com {local} vs {visitante} 2025 stats"
    print(f"   🔎 Buscando: '{query}'...")
    
    link_encontrado = None
    
    try:
        # Usamos DuckDuckGo para buscar
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=3))
            if results:
                link_encontrado = results[0]['href']
                print(f"   🔗 Enlace encontrado: {link_encontrado}")
            else:
                print("   ❌ No se encontraron resultados en la búsqueda.")
                return None
    except Exception as e:
        print(f"   ❌ Error en el buscador: {e}")
        return None

    # 2. ENTRAR EN LA WEB (SCRAPING)
    if link_encontrado:
        try:
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            }
            response = requests.get(link_encontrado, headers=headers, timeout=10)
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Besoccer suele tener una tabla de estadísticas con barras de progreso
                # Vamos a buscar filas que contengan números y texto
                
                stats = {
                    "goles": {"local": 1.5, "visitante": 1.5, "total": 3.0}, # Valores por defecto
                    "corners": {"local": 5, "visitante": 4, "total": 9},
                    "tarjetas": {"local": 2, "visitante": 2, "total": 4},
                    "tiros": {"local": 12, "visitante": 10, "total": 22}
                }
                
                # Buscamos todas las filas de estadísticas (suelen ser 'tr' en tablas)
                # O divs con clases específicas. En Besoccer cambian, así que buscamos por TEXTO.
                
                def encontrar_valor(texto_clave):
                    # Busca el elemento que contenga el texto (ej: "Córners")
                    elemento = soup.find(string=re.compile(texto_clave, re.IGNORECASE))
                    if elemento:
                        # Besoccer pone: [Valor Local] [Texto] [Valor Visitante]
                        # Subimos al padre para encontrar los números hermanos
                        padre = elemento.find_parent('tr') or elemento.find_parent('div', class_='row')
                        if padre:
                            texto_completo = padre.get_text(strip=True)
                            # Extraemos todos los números de esa fila
                            numeros = re.findall(r'\d+', texto_completo)
                            if len(numeros) >= 2:
                                return int(numeros[0]), int(numeros[-1])
                    return None, None

                # Extraer Córners
                c_loc, c_vis = encontrar_valor("Corner")
                if c_loc is not None:
                    stats['corners'] = {"local": c_loc, "visitante": c_vis, "total": c_loc + c_vis}
                    print(f"   ✅ Córners encontrados: {c_loc} - {c_vis}")

                # Extraer Tarjetas (Yellow cards)
                t_loc, t_vis = encontrar_valor("Yellow")
                if t_loc is not None:
                    stats['tarjetas'] = {"local": t_loc, "visitante": t_vis, "total": t_loc + t_vis}
                    print(f"   ✅ Tarjetas encontradas: {t_loc} - {t_vis}")
                    
                # Extraer Tiros (Shots)
                s_loc, s_vis = encontrar_valor("Shots")
                if s_loc is not None:
                    stats['tiros'] = {"local": s_loc, "visitante": s_vis, "total": s_loc + s_vis}
                    print(f"   ✅ Tiros encontrados: {s_loc} - {s_vis}")
                
                # Intentamos extraer Goles recientes de la cabecera (esto es más complejo, mantenemos promedio si falla)
                # ... (Lógica simple: mantenemos el defecto para no romper)

                return stats
            else:
                print("   ❌ La web rechazó la conexión.")
                return None
        except Exception as e:
            print(f"   ❌ Error leyendo la web: {e}")
            return None
    
    return None
