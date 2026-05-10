"""
Combined GreenMorphism App - Playful 8-bit UI with Real Sensor Monitoring
Merges the fun Tamagotchi/camera approach with serious sensor logic and recommendations
"""
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any
from PIL import Image, ImageDraw
import random
import streamlit as st

# Try to import Arduino App Lab libraries, fall back to standard Streamlit
try:
    from arduino.app_bricks.streamlit_ui import st as arduino_st
    from arduino.app_utils import Bridge
    ARDUINO_MODE = True
except ImportError:
    ARDUINO_MODE = False
    
    # Mock Bridge for local testing with realistic sensor ranges
    class Bridge:
        @staticmethod
        def call(sensor_name: str) -> int | None:
            """Mock Bridge for local testing with realistic sensor ranges."""
            if "temp" in sensor_name.lower():
                return random.randint(8, 26)
            elif "humidity" in sensor_name.lower():
                return random.randint(300, 820)
            else:
                return random.randint(300, 800)

# --- PAGE CONFIGURATION ---
st.set_page_config(page_title="🌱 GreenMorphism", layout="wide")

# --- 8-BIT AESTHETIC STYLING ---
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Press+Start+2P&display=swap');

html, body, [class*="css"] {
    font-family: 'Press Start 2P', 'Courier New', monospace !important;
    background-color: #f5f5f5 !important;
    color: #000000 !important;
}

/* 8-bit Button Style */
.stButton>button {
    background-color: #4CAF50 !important;
    color: #000000 !important;
    border: 4px solid #2E7D32 !important;
    border-radius: 0px !important;
    box-shadow: 4px 4px 0px #000000 !important;
    text-transform: uppercase;
    font-family: 'Press Start 2P', 'Courier New', monospace !important;
    padding: 10px 20px;
    font-weight: bold !important;
    font-size: 12px !important;
}

.stButton>button:hover {
    box-shadow: 2px 2px 0px #000000 !important;
    transform: translate(2px, 2px);
}

.stButton>button:active {
    box-shadow: 0px 0px 0px #000000 !important;
    transform: translate(4px, 4px);
}

/* 8-bit Dialog Box */
.rpg-dialog {
    background-color: #666666;
    border: 4px solid #000000;
    color: #ffffff;
    padding: 15px;
    font-family: 'Press Start 2P', monospace;
    margin: 10px 0;
    line-height: 1.5;
}

/* Status Indicators */
.status-healthy {
    background-color: #8BAC0F;
    color: #000000;
    padding: 15px;
    border: 4px solid #9BBC0F;
    text-align: center;
    font-weight: bold;
}

.status-warning {
    background-color: #FF8C00;
    color: #000000;
    padding: 15px;
    border: 4px solid #FFB84D;
    text-align: center;
    font-weight: bold;
}

.status-critical {
    background-color: #FF0000;
    color: #ffffff;
    padding: 15px;
    border: 4px solid #ffffff;
    text-align: center;
    font-weight: bold;
    animation: blink 1s linear infinite;
}

@keyframes blink {
    50% { opacity: 0.3; }
}

/* Headers */
h1, h2, h3 {
    color: #000000 !important;
    text-shadow: none;
}

/* Tabs */
[data-baseweb="tab-list"] {
    background-color: #e0e0e0;
    border-bottom: 4px solid #000000;
}

[data-testid="stTab"] {
    color: #000000;
}

/* Metrics */
[data-testid="metric-container"] {
    background-color: #e8e8e8 !important;
    border: 3px solid #000000 !important;
    border-radius: 0px !important;
    padding: 15px;
    color: #000000 !important;
}

/* Regular text and paragraphs */
p, span, div, label {
    color: #000000 !important;
}

/* Ensure good contrast on everything */
body, html {
    color: #000000 !important;
}

/* Selectbox styling */
[data-testid="stSelectbox"] {
    color: #000000 !important;
}

.stSelectbox label, [data-testid="stSelectbox"] label {
    color: #000000 !important;
}

/* Input and select elements */
input, select, [data-testid="stSelectbox"] > div {
    background-color: #ffffff !important;
    color: #000000 !important;
    border: 2px solid #000000 !important;
}

/* Text for all elements */
[data-testid="stText"] {
    color: #000000 !important;
}

/* Caption text */
[data-testid="stCaption"] {
    color: #000000 !important;
}

/* Markdown text */
[data-testid="stMarkdownContainer"] {
    color: #000000 !important;
}

/* Divider */
hr {
    border-color: #000000 !important;
}

/* Success/Warning/Error boxes */
[data-testid="stAlert"] {
    color: #000000 !important;
}
</style>
""", unsafe_allow_html=True)

# --- DATA MODELS ---
@dataclass
class Sensor:
    """Represents a single sensor."""
    id: str
    name: str
    emoji: str
    bridge_func: str
    unit: str = "%"
    min_threshold: float = 20
    optimal_min: float = 40
    optimal_max: float = 80
    max_threshold: float = 90


@dataclass
class Plant:
    """Represents a plant with its sensors."""
    id: str
    name: str
    emoji: str
    description: str
    sensors: list[Sensor] = field(default_factory=list)


# --- PLANTS CONFIGURATION ---
PLANTS = [
    Plant(
        id="rosemary_1",
        name="Rosemary",
        emoji="🌿",
        description="Mediterranean native aromatic shrub",
        sensors=[
            Sensor("moisture", "Soil Moisture", "💧", "read_moisture_1", min_threshold=15, optimal_min=30, optimal_max=60),
            Sensor("light", "Light Level", "☀️", "read_light", min_threshold=40, optimal_min=70, optimal_max=100),
            Sensor("temp", "Temperature", "🌡️", "read_temp", unit="°C", min_threshold=8, optimal_min=15, optimal_max=25),
        ]
    ),
    Plant(
        id="hottentot_fig",
        name="Hottentot Fig",
        emoji="🌵",
        description="Invasive species monitoring",
        sensors=[
            Sensor("moisture", "Soil Moisture", "💧", "read_moisture_1", min_threshold=10, optimal_min=20, optimal_max=50),
            Sensor("light", "Light Level", "☀️", "read_light", min_threshold=50, optimal_min=80, optimal_max=100),
            Sensor("humidity", "Air Humidity", "💨", "read_humidity", min_threshold=30, optimal_min=45, optimal_max=75),
        ]
    ),
]

# --- INITIALIZE SESSION STATE ---
if "current_plant_id" not in st.session_state:
    st.session_state.current_plant_id = PLANTS[0].id
if "page" not in st.session_state:
    st.session_state.page = "Monitor"


# --- HELPER FUNCTIONS ---
def get_plant_by_id(plant_id: str) -> Plant | None:
    """Get plant by ID."""
    return next((p for p in PLANTS if p.id == plant_id), None)


def read_sensor_value(sensor: Sensor) -> float | None:
    """Read a sensor value using the Arduino Bridge."""
    try:
        raw_value = Bridge.call(sensor.bridge_func)
        if raw_value is None:
            return None
        if sensor.unit == "%":
            return (raw_value / 1023.0) * 100
        return float(raw_value)
    except Exception as e:
        return None


def get_recommendation(sensor: Sensor, status: str, value: float) -> str:
    """Generate autonomous recommendations based on sensor status."""
    sensor_type = sensor.id.lower()
    
    if "moisture" in sensor_type:
        if status == "critical" and value < sensor.min_threshold:
            return "🚨 CRITICAL: Water the plant immediately!"
        elif status == "warning" and value < sensor.optimal_min:
            return "💧 Water needed - soil is too dry"
        elif status == "critical" and value > sensor.max_threshold:
            return "🚨 CRITICAL: Too much water - check drainage!"
    elif "light" in sensor_type:
        if status == "critical" and value < sensor.min_threshold:
            return "🚨 CRITICAL: Move to much brighter location!"
        elif status == "warning" and value < sensor.optimal_min:
            return "☀️ Need more light - move closer to window"
    elif "temp" in sensor_type:
        if status == "critical" and value < sensor.min_threshold:
            return "🚨 CRITICAL: Too cold - provide frost protection!"
        elif status == "warning" and value < sensor.optimal_min:
            return "🌡️ Temperature too low - move to warmer spot"
    
    return ""


def get_sensor_status(value: float, sensor: Sensor) -> tuple[str, str, str]:
    """Determine sensor status, message, and recommendation."""
    if value < sensor.min_threshold:
        status = "critical"
        message = f"CRITICAL: {sensor.name} is too low!"
    elif value < sensor.optimal_min:
        status = "warning"
        message = f"WARNING: {sensor.name} is below optimal"
    elif value > sensor.max_threshold:
        status = "critical"
        message = f"CRITICAL: {sensor.name} is too high!"
    elif value > sensor.optimal_max:
        status = "warning"
        message = f"WARNING: {sensor.name} is above optimal"
    else:
        status = "optimal"
        message = f"OK: {sensor.name} is in ideal range"
    
    recommendation = get_recommendation(sensor, status, value)
    return status, message, recommendation


# --- MAIN APP ---
st.title("👾 GreenMorphism 8-BIT")
st.markdown("<p style='color: #000000; font-size: 1.1rem;'>Playful sensor monitoring for urban gardens</p>", unsafe_allow_html=True)
st.divider()

# Top navigation
nav_col1, nav_col2, nav_col3, nav_col4, nav_col5 = st.columns(5)

with nav_col1:
    if st.button("🌱 MONITOR", use_container_width=True, type="primary" if st.session_state.page == "Monitor" else "secondary"):
        st.session_state.page = "Monitor"
        st.rerun()

with nav_col2:
    if st.button("📷 SCANNER", use_container_width=True, type="primary" if st.session_state.page == "Scanner" else "secondary"):
        st.session_state.page = "Scanner"
        st.rerun()

with nav_col3:
    if st.button("🐾 BIODIVERSITY", use_container_width=True, type="primary" if st.session_state.page == "Biodiversity" else "secondary"):
        st.session_state.page = "Biodiversity"
        st.rerun()

with nav_col4:
    if st.button("🌾 PLANTS", use_container_width=True, type="primary" if st.session_state.page == "Plants" else "secondary"):
        st.session_state.page = "Plants"
        st.rerun()

with nav_col5:
    if st.button("⚙️ EDGE ACTIONS", use_container_width=True, type="primary" if st.session_state.page == "Edge Actions" else "secondary"):
        st.session_state.page = "Edge Actions"
        st.rerun()

st.markdown("---")

# === MONITOR PAGE ===
if st.session_state.page == "Monitor":
    # Sidebar plant selector
    with st.sidebar:
        st.markdown("<div class='rpg-dialog'>SELECT YOUR PLANT</div>", unsafe_allow_html=True)
        plant_names = {p.id: p.name for p in PLANTS}
        plant_ids = [p.id for p in PLANTS]
        current_index = plant_ids.index(st.session_state.current_plant_id)
        st.markdown("<p style='color: #000000;'>🪴 Choose:</p>", unsafe_allow_html=True)
        selected_plant_id = st.selectbox(
            label="Plant Selection",
            options=plant_ids,
            format_func=lambda x: plant_names[x],
            index=current_index,
            key="plant_selector",
            label_visibility="collapsed"
        )
        st.session_state.current_plant_id = selected_plant_id
    
    current_plant = get_plant_by_id(st.session_state.current_plant_id)
    
    col_sprite, col_stats = st.columns([1, 2])
    
    with col_sprite:
        # Playful plant sprite
        st.markdown(f"<div style='text-align: center; font-size: 120px;'>{current_plant.emoji}</div>", unsafe_allow_html=True)
    
    with col_stats:
        st.markdown(f"<h2 style='color: #000000; font-size: 2rem;'>{current_plant.name}</h2>", unsafe_allow_html=True)
        st.markdown(f"<p style='color: #000000; font-size: 1.2rem;'>{current_plant.description}</p>", unsafe_allow_html=True)
        
        # Sensor readings
        all_recommendations = []
        critical_count = 0
        warning_count = 0
        
        for sensor in current_plant.sensors:
            value = read_sensor_value(sensor)
            if value is not None:
                status, message, rec = get_sensor_status(value, sensor)
                
                # Determine color based on status
                if status == "critical":
                    status_color = "#FF0000"
                    critical_count += 1
                    if rec:
                        all_recommendations.append(rec)
                elif status == "warning":
                    status_color = "#FF8C00"
                    warning_count += 1
                    if rec:
                        all_recommendations.append(rec)
                else:  # optimal
                    status_color = "#4CAF50"
                
                # Show sensor as bar
                bloques = int(min(10, (value / 100) * 10))
                barra = "█" * bloques + "░" * (10 - bloques)
                st.write(f"<span style='color: {status_color}; font-size: 1.1rem; font-weight: bold;'>{sensor.emoji} {sensor.name}: {barra} {value:.1f}{sensor.unit}</span>", unsafe_allow_html=True)
    
    st.divider()
    
    # Show recommendations prominently
    if all_recommendations:
        st.markdown("<h3>⚡ ACTIONS NEEDED!</h3>", unsafe_allow_html=True)
        for rec in all_recommendations:
            if "CRITICAL" in rec:
                st.markdown(f"<div class='status-critical'>{rec}</div>", unsafe_allow_html=True)
            else:
                st.markdown(f"<div class='status-warning'>{rec}</div>", unsafe_allow_html=True)
    else:
        st.markdown("<div class='status-healthy'>✅ ALL SYSTEMS OPTIMAL!</div>", unsafe_allow_html=True)
    
    st.divider()
    
    # Health summary
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("CRITICAL", critical_count)
    with col2:
        st.metric("WARNINGS", warning_count)
    with col3:
        st.metric("SENSORS", len(current_plant.sensors))

# === SCANNER PAGE (CAMERA) ===
elif st.session_state.page == "Scanner":
    st.markdown("<div class='rpg-dialog'>PLANT DIAGNOSTIC SCANNER</div>", unsafe_allow_html=True)
    st.markdown("<p style='color: #000000; font-size: 1.2rem;'>Point camera at a leaf to analyze plant health</p>", unsafe_allow_html=True)
    st.divider()
    
    col_camera, col_result = st.columns([2, 1])
    
    with col_camera:
        captura = st.camera_input("📷 Initializing scanner...")
        
    with col_result:
        if captura:
            # Process image with crosshair
            img = Image.open(captura)
            draw = ImageDraw.Draw(img)
            w, h = img.size
            centro_x, centro_y = w // 2, h // 2
            
            # Draw crosshair
            color_mira = "#00BFFF"
            draw.line((centro_x - 40, centro_y, centro_x + 40, centro_y), fill=color_mira, width=5)
            draw.line((centro_x, centro_y - 40, centro_x, centro_y + 40), fill=color_mira, width=5)
            
            st.image(img, caption="SCAN COMPLETE")
            
            # Simulated diagnosis
            resultado = random.choice(["healthy", "pest", "disease", "water_stress"])
            
            if resultado == "healthy":
                st.markdown("<div class='status-healthy'>✅ PLANT HEALTHY<br>+50 XP</div>", unsafe_allow_html=True)
            elif resultado == "water_stress":
                st.markdown("<div class='status-warning'>⚠️ WATER STRESS<br>INCREASE WATERING</div>", unsafe_allow_html=True)
            elif resultado == "pest":
                st.markdown("<div class='status-critical'>🚨 PEST DETECTED<br>TREAT IMMEDIATELY</div>", unsafe_allow_html=True)
            else:
                st.markdown("<div class='status-critical'>🚨 DISEASE DETECTED<br>SEEK HELP</div>", unsafe_allow_html=True)

# === BIODIVERSITY PAGE ===
elif st.session_state.page == "Biodiversity":
    st.markdown("<div class='rpg-dialog'>BIODIVERSITY SAFARI</div>", unsafe_allow_html=True)
    st.markdown("<p style='color: #000000; font-size: 1.2rem;'>Discover urban garden visitors</p>", unsafe_allow_html=True)
    st.divider()
    
    if st.button("🔍 DETECT SPECIES"):
        species_found = random.choice([
            ("🐦 Gorrión", "Common Sparrow - +10 XP"),
            ("🦋 Mariposa", "Butterfly - +15 XP"),
            ("🐝 Abeja", "Bee - +20 XP"),
            ("🐛 Escarabajo", "Beetle - +12 XP"),
            ("🐢 Caracol", "Snail - +8 XP"),
        ])
        st.markdown(f"<div class='status-healthy'>✅ NEW SPECIES!<br>{species_found[0]}<br>{species_found[1]}</div>", unsafe_allow_html=True)
    
    st.markdown("### Discovered Species")
    cols = st.columns(3)
    species_list = [
        ("🐦", "Gorrión"),
        ("🦋", "Mariposa"),
        ("🐝", "Abeja"),
        ("🐛", "Escarabajo"),
        ("🐢", "Caracol"),
        ("❓", "???"),
    ]
    
    for idx, (emoji, name) in enumerate(species_list):
        with cols[idx % 3]:
            st.markdown(f"<div style='border: 3px solid #000000; padding: 15px; text-align: center; background-color: #e8e8e8;'><div style='font-size: 2rem;'>{emoji}</div><div style='color: #000000; font-weight: bold;'>{name}</div></div>", unsafe_allow_html=True)

# === PLANTS GALLERY PAGE ===
elif st.session_state.page == "Plants":
    st.markdown("<div class='rpg-dialog'>GARDEN COLLECTION</div>", unsafe_allow_html=True)
    st.markdown("<p style='color: #000000; font-size: 1.2rem;'>All plants in your urban garden</p>", unsafe_allow_html=True)
    st.divider()
    
    for plant in PLANTS:
        col1, col2, col3 = st.columns([0.5, 2, 1])
        
        with col1:
            st.markdown(f"<div style='font-size: 60px; text-align: center;'>{plant.emoji}</div>", unsafe_allow_html=True)
        
        with col2:
            st.markdown(f"<div style='color: #000000; font-weight: bold; font-size: 1.3rem;'>{plant.name}</div>", unsafe_allow_html=True)
            st.markdown(f"<div style='color: #000000;'>{plant.description}</div>", unsafe_allow_html=True)
            st.markdown(f"<div style='color: #000000;'>Sensors: {len(plant.sensors)}</div>", unsafe_allow_html=True)
        
        with col3:
            if st.button(f"SELECT", key=f"select_{plant.id}", use_container_width=True, type="primary"):
                st.session_state.current_plant_id = plant.id
                st.session_state.page = "Monitor"
                st.rerun()
        
        st.divider()

# === EDGE ACTIONS PAGE ===
elif st.session_state.page == "Edge Actions":
    st.markdown("<div class='rpg-dialog'>EDGE ACTIONS & AUTOMATION</div>", unsafe_allow_html=True)
    st.markdown("<p style='color: #000000; font-size: 1.2rem;'>Control hardware actuators directly</p>", unsafe_allow_html=True)
    st.divider()
    
    # Obtener valores actuales de la planta seleccionada
    current_plant = get_plant_by_id(st.session_state.current_plant_id)
    
    temp_val = "N/A"
    light_val = "N/A"
    moist_val = "N/A"
    
    raw_temp = 0.0
    raw_light = 0.0
    raw_moist = 100.0
    
    for sensor in current_plant.sensors:
        val = read_sensor_value(sensor)
        if val is not None:
            if "temp" in sensor.id.lower():
                temp_val = f"{val:.1f}{sensor.unit}"
                raw_temp = val
            elif "light" in sensor.id.lower():
                light_val = f"{val:.1f}{sensor.unit}"
                raw_light = val
            elif "moist" in sensor.id.lower():
                moist_val = f"{val:.1f}{sensor.unit}"
                raw_moist = val
                
    st.markdown("<h3>📊 Actual Sensor Data</h3>", unsafe_allow_html=True)
    sc1, sc2, sc3 = st.columns(3)
    sc1.metric("🌡️ Temperature", temp_val)
    sc2.metric("☀️ Light", light_val)
    sc3.metric("💧 Moisture", moist_val)
    st.divider()

    # Lógica autónoma del MVP (Árbol de Decisión Edge)
    auto_pump = raw_moist < 30.0
    # Ajustamos temporalmente la regla de calor para que salte con valores simulados
    auto_shade = raw_temp > 24.0 and raw_light > 70.0

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("<div style='border: 3px solid #000000; padding: 15px; background-color: #e8e8e8;'>", unsafe_allow_html=True)
        st.markdown("<h3>💧 WR Pump Control</h3>", unsafe_allow_html=True)
        st.markdown("<p style='color: #000000; font-size: 0.9em;'>Autonomous Rule: Moisture &lt; 30%</p>", unsafe_allow_html=True)
        
        if auto_pump:
            st.markdown("<div class='status-critical'>🚨 SEDIENTA<br>▶ BOMBA ACTIVADA</div>", unsafe_allow_html=True)
        else:
            st.markdown("<div class='status-healthy'>✅ HUMEDAD OK<br>⏸ BOMBA APAGADA</div>", unsafe_allow_html=True)
            
        st.divider()
        if st.button("MANUAL OVERRIDE", type="secondary", key="btn_pump"):
            st.success("💧 Manual pump activated!")
        st.markdown("</div>", unsafe_allow_html=True)

    with col2:
        st.markdown("<div style='border: 3px solid #000000; padding: 15px; background-color: #e8e8e8;'>", unsafe_allow_html=True)
        st.markdown("<h3>☀️ Shade Canopy</h3>", unsafe_allow_html=True)
        st.markdown("<p style='color: #000000; font-size: 0.9em;'>Autonomous Rule: Heat & High Light</p>", unsafe_allow_html=True)
        
        if auto_shade:
            st.markdown("<div class='status-critical'>🚨 CALOR EXTREMO<br>▶ TOLDO DESPLEGADO</div>", unsafe_allow_html=True)
        else:
            st.markdown("<div class='status-healthy'>✅ CLIMA OK<br>⏸ TOLDO RECOGIDO</div>", unsafe_allow_html=True)
            
        st.divider()
        if st.button("MANUAL OVERRIDE", type="secondary", key="btn_shade"):
            st.success("☀️ Manual shade deployment!")
        st.markdown("</div>", unsafe_allow_html=True)

st.markdown("---")
st.markdown("<p style='color: #000000; font-size: 0.9rem;'>🌍 GreenMorphism v8-BIT - Urban Garden Automation</p>", unsafe_allow_html=True)
