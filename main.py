import streamlit as st
from PIL import Image, ImageDraw
import random

# --- CONFIGURACIÓN DE PÁGINA ---
st.set_page_config(page_title="Refugio Climático 8-bit", layout="wide")

# --- ESTÉTICA GENERAL (STREAMLIT CSS HACK) ---
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Press+Start+2P&display=swap');

html, body, [class*="css"] {
    font-family: 'Press Start 2P', 'Courier New', monospace !important;
}

/* Botones estilo máquina recreativa */
.stButton>button {
    background-color: #4CAF50 !important;
    color: white !important;
    border: 4px solid #2E7D32 !important;
    border-radius: 0px !important;
    box-shadow: 4px 4px 0px #000000 !important;
    text-transform: uppercase;
    font-family: 'Press Start 2P', 'Courier New', monospace !important;
    padding: 10px 20px;
}

.stButton>button:active {
    box-shadow: 0px 0px 0px #000000 !important;
    transform: translate(4px, 4px);
}

/* Cajas de diálogo de RPG */
.rpg-dialog {
    background-color: black;
    border: 4px solid white;
    color: #8BAC0F;
    padding: 15px;
    font-family: 'Press Start 2P', monospace;
    margin: 10px 0;
    line-height: 1.5;
}

/* Diagnósticos */
.status-green {
    background-color: #8BAC0F;
    color: black;
    padding: 15px;
    border: 4px solid #9BBC0F;
    text-align: center;
    font-weight: bold;
}

.status-alert {
    background-color: #FF0000;
    color: white;
    padding: 15px;
    border: 4px solid white;
    text-align: center;
    font-weight: bold;
    animation: blink 1s linear infinite;
}

@keyframes blink {
    50% { opacity: 0.3; }
}

/* Textos adaptados para legibilidad */
h1, h2, h3 {
    color: #8B4513 !important;
    text-shadow: 2px 2px #A0522D;
}
</style>
""", unsafe_allow_html=True)

st.title("👾 Refugio Climático")

# Inicialización de estado
if 'humedad' not in st.session_state:
    st.session_state.humedad = 20

# Menú superior o Tabs
tab1, tab2, tab3 = st.tabs(["🌱 Tamagotchi", "🐾 Pokédex", "🩺 Doctor"])

# ---------------------------------------------------------
# A. EL TAMAGOTCHI COMUNITARIO 
# ---------------------------------------------------------
with tab1:
    st.header("Tamagotchi Comunitario")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Sprite de la planta simulado con Emojis grandes y color de contenedor
        st.markdown("<div style='text-align: center; font-size: 100px; padding: 20px; border: 4px solid #8B4513; background-color: #A0522D;'>", unsafe_allow_html=True)
        if st.session_state.humedad < 30:
            st.markdown("🥀💦", unsafe_allow_html=True) # Sedienta
        else:
            st.markdown("🌿✨", unsafe_allow_html=True) # Sana
        st.markdown("</div>", unsafe_allow_html=True)
        
    with col2:
        # UI Métricas (Barra de corazones/bloques)
        st.markdown("### ESTADO VITAL")
        
        bloques = int(st.session_state.humedad / 10)
        barra = "🟩" * bloques + "⬛" * (10 - bloques)
        st.write(f"HUMEDAD: {barra} {st.session_state.humedad}%")
        
        st.write("LUZ: ☀️☀️☀️ (Alta)")
        
        if st.session_state.humedad < 30:
            st.markdown("<div class='rpg-dialog'>La planta está sedienta... ¡Necesita agua!</div>", unsafe_allow_html=True)
        else:
            st.markdown("<div class='rpg-dialog'>¡Planta en estado óptimo! Gracias por cuidarla.</div>", unsafe_allow_html=True)
            
        if st.button("🌊 REGAR", key="regar_btn"):
            st.session_state.humedad = 90
            st.rerun()

# ---------------------------------------------------------
# B. SAFARI DE BIODIVERSIDAD
# ---------------------------------------------------------
with tab2:
    st.header("Safari de Biodiversidad")
    
    # Simular una detección
    if st.button("🔍 SIMULAR DETECCIÓN"):
        st.markdown("<div class='rpg-dialog'>¡NUEVO VISITANTE DETECTADO!</div>", unsafe_allow_html=True)
        st.success("¡Has descubierto un Pájaro (+10 XP)!")
        
    st.markdown("### Galería de Biodiversidad")
    
    c1, c2, c3 = st.columns(3)
    
    # Cuadrículas de biodiversidad
    with c1:
        st.markdown("<div style='border: 4px solid #8BAC0F; padding: 10px; text-align: center;'>🐦<br>Gorrión</div>", unsafe_allow_html=True)
    with c2:
        st.markdown("<div style='border: 4px solid #8BAC0F; padding: 10px; text-align: center;'>🦋<br>Mariposa</div>", unsafe_allow_html=True)
    with c3:
        st.markdown("<div style='border: 4px dashed #777; padding: 10px; text-align: center; color: #777;'>❓<br>Desconocido</div>", unsafe_allow_html=True)

# ---------------------------------------------------------
# C. MODO "DOCTOR PLANTA"
# ---------------------------------------------------------
with tab3:
    st.header("Doctor Planta (Escáner)")
    st.markdown("<div class='rpg-dialog'>Apunta la cámara a una hoja para diagnosticar...</div>", unsafe_allow_html=True)
    
    col_cam, col_res = st.columns([2, 1])
    
    with col_cam:
        captura = st.camera_input("Iniciando Modo Escáner...")
        
    with col_res:
        if captura:
            # Procesamiento con PIL para agregar mira pixelada
            img = Image.open(captura)
            draw = ImageDraw.Draw(img)
            w, h = img.size
            centro_x, centro_y = w // 2, h // 2
            
            # Dibujar mira (crosshair) color rojo/verde lima
            color_mira = "#00BFFF"
            draw.line((centro_x - 30, centro_y, centro_x + 30, centro_y), fill=color_mira, width=4)
            draw.line((centro_x, centro_y - 30, centro_x, centro_y + 30), fill=color_mira, width=4)
            
            st.image(img, caption="Análisis completado")
            
            # Resultado simulado del modelo
            resultado = random.choice(["sana", "plaga"])
            
            if resultado == "sana":
                st.markdown("<div class='status-green'>ESTADO: SANA. +50XP</div>", unsafe_allow_html=True)
            else:
                st.markdown("<div class='status-alert'>ALERTA: PLAGA DETECTADA</div>", unsafe_allow_html=True)

