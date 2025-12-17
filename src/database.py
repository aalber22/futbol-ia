import os
from supabase import create_client, Client
from dotenv import load_dotenv

# Cargar variables de entorno del archivo .env
load_dotenv()

# --- CORRECCIÓN AQUÍ ---
# Pedimos el NOMBRE de la variable, no el valor
# ESTO ES LO CORRECTO ✅
url = os.environ.get("SUPABASE_URL")
key = os.environ.get("SUPABASE_KEY")
# -----------------------

if not url or not key:
    raise ValueError("❌ Error: Faltan las claves en el archivo .env")

# Crear y exportar la conexión para que otros archivos la usen
supabase: Client = create_client(url, key)

def get_supabase_client():
    return supabase
