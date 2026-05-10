"""
Smart Garden Dashboard with Digital Twins - Real-time monitoring via Streamlit.
Optimized for Arduino App Lab 0.7.0
Supports multiple plants with individual sensor profiles.
"""
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

# Try to import Arduino App Lab libraries, fall back to standard Streamlit
try:
    from arduino.app_bricks.streamlit_ui import st
    from arduino.app_utils import Bridge
    ARDUINO_MODE = True
except ImportError:
    import streamlit as st
    ARDUINO_MODE = False
    
    # Mock Bridge for local testing
    class Bridge:
        @staticmethod
        def call(sensor_name: str) -> int | None:
            """Mock Bridge for local testing with realistic sensor ranges."""
            import random
            
            # Return realistic mock data based on sensor type
            if "temp" in sensor_name.lower():
                # Temperature: 8-26°C (realistic Barcelona range)
                return random.randint(8, 26)
            elif "humidity" in sensor_name.lower():
                # Humidity: 30-80% (0-1023 raw value range)
                return random.randint(300, 820)
            else:
                # Moisture, Light, and other analog sensors: 300-800 (0-1023 raw)
                return random.randint(300, 800)

# Page configuration
st.set_page_config(
    page_title="🌱 Smart Garden",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Professional CSS styling - minimal, clean, quality over quantity
st.markdown("""
<style>
    /* Global typography and spacing */
    body {
        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', sans-serif;
        background-color: #ffffff;
        color: #1f2937;
    }
    
    /* Headers and titles */
    h1 {
        font-size: 2.5rem;
        font-weight: 700;
        letter-spacing: -0.02em;
        color: #111827;
        margin-bottom: 0.5rem;
    }
    
    h2 {
        font-size: 1.875rem;
        font-weight: 600;
        letter-spacing: -0.01em;
        color: #1f2937;
        margin-bottom: 1rem;
    }
    
    h3 {
        font-size: 1.25rem;
        font-weight: 600;
        color: #374151;
        margin-top: 1.5rem;
        margin-bottom: 0.75rem;
    }
    
    /* Metric cards - sophisticated and minimal */
    [data-testid="metric-container"] {
        background: linear-gradient(135deg, #f9fafb 0%, #ffffff 100%);
        border: 1px solid #e5e7eb;
        border-radius: 12px;
        padding: 1.5rem;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.04);
        transition: all 0.2s ease;
    }
    
    [data-testid="metric-container"]:hover {
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
        border-color: #d1d5db;
    }
    
    [data-testid="metric-container"] .metric-label {
        font-size: 0.875rem;
        font-weight: 600;
        color: #6b7280;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        margin-bottom: 0.5rem;
    }
    
    [data-testid="metric-container"] .metric-value {
        font-size: 2rem;
        font-weight: 700;
        color: #111827;
    }
    
    /* Status containers */
    [data-testid="column"] > div > div > div > [data-testid="stAlert"] {
        border-radius: 8px;
        border-left-width: 3px;
        padding: 1rem;
        font-size: 0.95rem;
    }
    
    /* Success status - green accent */
    [data-testid="stAlert"][data-state="success"] {
        background-color: #f0fdf4;
        border-left-color: #16a34a;
        color: #166534;
    }
    
    /* Warning status - amber accent */
    [data-testid="stAlert"][data-state="warning"] {
        background-color: #fffbeb;
        border-left-color: #d97706;
        color: #92400e;
    }
    
    /* Error status - red accent */
    [data-testid="stAlert"][data-state="error"] {
        background-color: #fef2f2;
        border-left-color: #dc2626;
        color: #991b1b;
    }
    
    /* Info status - blue accent */
    [data-testid="stAlert"][data-state="info"] {
        background-color: #f0f9ff;
        border-left-color: #0284c7;
        color: #0c4a6e;
    }
    
    /* Buttons - clean and modern */
    [data-testid="stBaseButton"] > button {
        border-radius: 8px;
        font-weight: 600;
        font-size: 0.95rem;
        padding: 0.5rem 1rem;
        border: 1px solid #e5e7eb;
        transition: all 0.2s ease;
    }
    
    [data-testid="stBaseButton"] > button:hover {
        transform: translateY(-1px);
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
    }
    
    /* Primary button */
    [data-testid="stBaseButton"] > button[kind="primary"] {
        background-color: #2563eb;
        color: #ffffff;
        border-color: #2563eb;
    }
    
    [data-testid="stBaseButton"] > button[kind="primary"]:hover {
        background-color: #1d4ed8;
    }
    
    /* Divider */
    hr {
        border: 0;
        border-top: 1px solid #e5e7eb;
        margin: 2rem 0;
    }
    
    /* Sidebar styling */
    .sidebar .stSelectbox label {
        font-weight: 600;
        color: #374151;
    }
    
    .sidebar .stSlider label {
        font-weight: 600;
        color: #374151;
    }
    
    /* Container borders */
    [data-testid="stContainer"] {
        border-radius: 12px;
        border: 1px solid #e5e7eb;
        padding: 1.5rem;
    }
    
    /* Responsive improvements */
    @media (max-width: 768px) {
        h1 {
            font-size: 1.875rem;
        }
        
        h2 {
            font-size: 1.5rem;
        }
    }
</style>
""", unsafe_allow_html=True)

# ===== PLANT AND SENSOR CONFIGURATION =====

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


# Define plants with their sensors
PLANTS = [
    Plant(
        id="rosemary_1",
        name="Rosemary (Rosmarinus officinalis)",
        emoji="",
        description="Mediterranean native aromatic shrub - urban resilience indicator",
        sensors=[
            Sensor("moisture", "Soil Moisture", "💧", "read_moisture_1", min_threshold=15, optimal_min=30, optimal_max=60),
            Sensor("light", "Light Level", "☀️", "read_light", min_threshold=40, optimal_min=70, optimal_max=100),
            Sensor("temp", "Temperature", "🌡️", "read_temp", unit="°C", min_threshold=8, optimal_min=15, optimal_max=25),
        ]
    ),
    Plant(
        id="hottentot_fig",
        name="Hottentot Fig (Carpobrotus edulis)",
        emoji="",
        description="Invasive species monitoring - coverage & control tracking",
        sensors=[
            Sensor("moisture", "Soil Moisture", "💧", "read_moisture_1", min_threshold=10, optimal_min=20, optimal_max=50),
            Sensor("light", "Light Level", "☀️", "read_light", min_threshold=50, optimal_min=80, optimal_max=100),
            Sensor("humidity", "Air Humidity", "💨", "read_humidity", min_threshold=30, optimal_min=45, optimal_max=75),
        ]
    ),
    Plant(
        id="native_grass",
        name="Native Grassland (Mixed Poaceae)",
        emoji="",
        description="Native Mediterranean grass mix - biodiversity indicator",
        sensors=[
            Sensor("moisture_2", "Soil Moisture", "💧", "read_moisture_2", min_threshold=20, optimal_min=35, optimal_max=65),
            Sensor("light", "Light Level", "☀️", "read_light", min_threshold=60, optimal_min=75, optimal_max=100),
            Sensor("temp", "Temperature", "🌡️", "read_temp", unit="°C", min_threshold=10, optimal_min=18, optimal_max=28),
        ]
    ),
    Plant(
        id="mediterranean_shrub",
        name="Mediterranean Shrub Zone",
        emoji="",
        description="Mixed Mediterranean shrubs - urban heat island mitigation",
        sensors=[
            Sensor("moisture", "Soil Moisture", "💧", "read_moisture_1", min_threshold=15, optimal_min=25, optimal_max=55),
            Sensor("light", "Light Level", "☀️", "read_light", min_threshold=50, optimal_min=70, optimal_max=100),
            Sensor("humidity", "Air Humidity", "💨", "read_humidity", min_threshold=25, optimal_min=40, optimal_max=70),
        ]
    ),
]


# Initialize session state
if "current_plant_id" not in st.session_state:
    st.session_state.current_plant_id = PLANTS[0].id
if "page" not in st.session_state:
    st.session_state.page = "Monitor"


def get_plant_by_id(plant_id: str) -> Plant | None:
    """Get plant by ID."""
    return next((p for p in PLANTS if p.id == plant_id), None)


def read_sensor_value(sensor: Sensor) -> float | None:
    """
    Read a sensor value using the Arduino Bridge.
    
    Args:
        sensor: Sensor object with bridge function name
        
    Returns:
        Sensor value, or None if error.
    """
    try:
        raw_value = Bridge.call(sensor.bridge_func)
        if raw_value is None:
            return None
        # Convert raw 0-1023 to percentage 0-100 (for analog sensors)
        if sensor.unit == "%":
            return (raw_value / 1023.0) * 100
        # For temperature, assume raw is already scaled
        return float(raw_value)
    except Exception as e:
        st.error(f"Error reading {sensor.name}: {e}")
        return None


def get_recommendation(sensor: Sensor, status: str, value: float) -> str:
    """Generate autonomous recommendations based on sensor status."""
    sensor_type = sensor.id.lower()
    
    # Recommendations for moisture sensors
    if "moisture" in sensor_type:
        if status == "critical" and value < sensor.min_threshold:
            return "🚨 ACTION: Water the plant immediately to prevent wilting"
        elif status == "warning" and value < sensor.optimal_min:
            return "💧 ACTION: Water the plant - soil is too dry"
        elif status == "critical" and value > sensor.max_threshold:
            return "🚨 ACTION: Improve drainage or reduce watering frequency. Check for root rot"
        elif status == "warning" and value > sensor.optimal_max:
            return "⚠️ ACTION: Reduce watering frequency - soil is too wet"
    
    # Recommendations for light sensors
    elif "light" in sensor_type:
        if status == "critical" and value < sensor.min_threshold:
            return "🚨 ACTION: Move plant to a much brighter location immediately"
        elif status == "warning" and value < sensor.optimal_min:
            return "☀️ ACTION: Increase light exposure - move closer to window or sunlight"
        elif status == "critical" and value > sensor.max_threshold:
            return "🚨 ACTION: Provide shade - plant is getting too much direct sun"
        elif status == "warning" and value > sensor.optimal_max:
            return "⚠️ ACTION: Provide partial shade to reduce light intensity"
    
    # Recommendations for temperature sensors
    elif "temp" in sensor_type:
        if status == "critical" and value < sensor.min_threshold:
            return "🚨 ACTION: Move plant to warmer location or provide frost protection"
        elif status == "warning" and value < sensor.optimal_min:
            return "🌡️ ACTION: Move away from cold drafts - temperature is too low"
        elif status == "critical" and value > sensor.max_threshold:
            return "🚨 ACTION: Move to cooler location and increase watering immediately"
        elif status == "warning" and value > sensor.optimal_max:
            return "⚠️ ACTION: Provide shade and increase water frequency"
    
    # Recommendations for humidity sensors
    elif "humidity" in sensor_type:
        if status == "critical" and value < sensor.min_threshold:
            return "🚨 ACTION: Humidity is critically low - mist plant daily or use humidifier"
        elif status == "warning" and value < sensor.optimal_min:
            return "💨 ACTION: Increase humidity - mist leaves or group plants together"
        elif status == "critical" and value > sensor.max_threshold:
            return "🚨 ACTION: Humidity is too high - improve air circulation and reduce watering"
        elif status == "warning" and value > sensor.optimal_max:
            return "⚠️ ACTION: Improve air flow to reduce humidity - risk of fungal disease"
    
    return ""


def get_sensor_status(value: float, sensor: Sensor) -> tuple[str, str, str]:
    """Determine sensor status, message, and autonomous recommendation."""
    status = ""
    message = ""
    
    if value < sensor.min_threshold:
        status = "critical"
        message = f"❌ Critical: {sensor.name} is critically low"
    elif value < sensor.optimal_min:
        status = "warning"
        message = f"⚠️ Low: {sensor.name} is below optimal"
    elif value > sensor.max_threshold:
        status = "critical"
        message = f"❌ Critical: {sensor.name} is too high"
    elif value > sensor.optimal_max:
        status = "warning"
        message = f"⚠️ High: {sensor.name} is above optimal"
    else:
        status = "optimal"
        message = f"✅ Optimal: {sensor.name} is in ideal range"
    
    recommendation = get_recommendation(sensor, status, value)
    return status, message, recommendation


def render_sensor_metric(sensor: Sensor) -> None:
    """Render a single sensor metric with sophisticated status visualization."""
    value = read_sensor_value(sensor)
    if value is None:
        st.warning(f"Could not read {sensor.name}")
        return

    # Determine status and colors
    status, message, recommendation = get_sensor_status(value, sensor)
    
    # Status color mapping
    status_colors = {
        "optimal": "#16a34a",      # green
        "warning": "#d97706",      # amber
        "critical": "#dc2626",     # red
    }
    
    status_indicators = {
        "optimal": "✓",
        "warning": "⚠",
        "critical": "!",
    }
    
    status_color = status_colors.get(status, "#6b7280")
    status_indicator = status_indicators.get(status, "•")
    
    # Calculate progress (0-100%)
    optimal_range = sensor.optimal_max - sensor.optimal_min
    if optimal_range <= 0:
        optimal_range = 1
    
    progress = min(100, max(0, ((value - sensor.optimal_min) / optimal_range) * 100))
    
    # Render metric with professional styling
    metric_label = f"{sensor.emoji} {sensor.name}"
    metric_value = f"{value:.1f} {sensor.unit}"
    
    col_metric, col_status = st.columns([4, 1])
    
    with col_metric:
        st.metric(label=metric_label, value=metric_value)
    
    with col_status:
        st.markdown(f"""
        <div style='
            display: flex;
            align-items: center;
            justify-content: center;
            width: 50px;
            height: 50px;
            border-radius: 50%;
            background-color: {status_color}20;
            border: 2px solid {status_color};
            font-size: 24px;
            font-weight: bold;
            color: {status_color};
        '>
        {status_indicator}
        </div>
        """, unsafe_allow_html=True)


def render_plant_status(plant: Plant) -> None:
    """Render overall plant status with sophisticated layout - recommendations first."""
    all_readings = {}
    critical_alerts = []
    critical_recommendations = []
    warnings = []
    warning_recommendations = []
    optimal_sensors = 0
    
    # Read all sensors
    for sensor in plant.sensors:
        value = read_sensor_value(sensor)
        if value is not None:
            all_readings[sensor.name] = value
            status, message, recommendation = get_sensor_status(value, sensor)
            
            if status == "critical":
                critical_alerts.append(message)
                if recommendation:
                    critical_recommendations.append(recommendation)
            elif status == "warning":
                warnings.append(message)
                if recommendation:
                    warning_recommendations.append(recommendation)
            else:
                optimal_sensors += 1
    
    # === ACTIONS SECTION (HIGH PRIORITY - SHOWN FIRST) ===
    all_recommendations = critical_recommendations + warning_recommendations
    if all_recommendations:
        st.markdown("### 🎯 RECOMMENDED ACTIONS")
        st.markdown("*These are the actions you should take to improve your plant's health:*")
        
        if critical_recommendations:
            st.markdown("#### 🚨 Urgent Actions (Execute Immediately)")
            for i, rec in enumerate(critical_recommendations, 1):
                st.error(f"**ACTION {i}:** {rec}")
        
        if warning_recommendations:
            st.markdown("#### ⚠️ Recommended Actions (Soon)")
            for i, rec in enumerate(warning_recommendations, 1):
                st.warning(f"**ACTION {i}:** {rec}")
        
        st.divider()
    
    # === HEALTH SUMMARY ===
    st.markdown("### 📊 Health Summary")
    health_col1, health_col2, health_col3 = st.columns(3)
    
    with health_col1:
        st.metric(
            label="✅ Optimal",
            value=optimal_sensors,
        )
    
    with health_col2:
        st.metric(
            label="⚠️ Warnings",
            value=len(warnings),
        )
    
    with health_col3:
        st.metric(
            label="🔴 Critical",
            value=len(critical_alerts),
        )
    
    st.divider()
    
    # === DETAILED ALERTS ===
    if critical_alerts or warnings:
        st.markdown("### 📋 Sensor Details")
        
        if critical_alerts:
            st.markdown("#### Critical Alerts")
            for alert in critical_alerts:
                st.error(alert)
        
        if warnings:
            st.markdown("#### Warnings")
            for warning in warnings:
                st.warning(warning)
    
    # === HEALTH STATUS ===
    if not critical_alerts and not warnings and all_readings:
        st.markdown("### ✅ Plant Status")
        st.success(f"All systems optimal! {plant.name} is thriving with perfect conditions.")


def page_monitor() -> None:
    """Monitor page - display plant sensors and status with professional design."""
    # Header
    st.title("🌱 Smart Garden Dashboard")
    st.markdown("Real-time monitoring of your plant's health and environmental conditions.")
    st.divider()
    
    # Sidebar plant selector
    with st.sidebar:
        st.subheader("🪴 Select Plant")
        plant_names = {p.id: f"{p.emoji} {p.name}" for p in PLANTS}
        selected_plant_id = st.selectbox(
            "Choose a plant to monitor:",
            options=[p.id for p in PLANTS],
            format_func=lambda x: plant_names[x],
            key="plant_selector"
        )
        st.session_state.current_plant_id = selected_plant_id
        
        st.divider()
        st.subheader("⚙️ Settings")
        refresh_interval = st.slider(
            "Auto-refresh interval (seconds)",
            min_value=5,
            max_value=60,
            value=10,
        )
        st.caption(f"⏱️ Last updated: {datetime.now().strftime('%H:%M:%S')}")
        
        st.divider()
        if ARDUINO_MODE:
            st.success("✅ Arduino App Lab Mode")
        else:
            st.info("🧪 Local Testing Mode (Mock Data)")
    
    # Get current plant
    current_plant = get_plant_by_id(st.session_state.current_plant_id)
    if not current_plant:
        st.error("Plant not found!")
        return
    
    # Plant header card
    st.markdown(f"## {current_plant.emoji} {current_plant.name}")
    st.markdown(f"_{current_plant.description}_")
    
    # Refresh button
    if st.button("🔄 Refresh Sensor Data", type="primary", use_container_width=True):
        st.rerun()
    
    st.divider()
    
    # === SENSOR METRICS SECTION (TOP) ===
    st.markdown("### 📡 Live Sensor Readings")
    if current_plant.sensors:
        cols = st.columns(min(3, len(current_plant.sensors)))
        for i, sensor in enumerate(current_plant.sensors):
            with cols[i % len(cols)]:
                render_sensor_metric(sensor)
    
    st.divider()
    
    # === RENDER PLANT STATUS (RECOMMENDATIONS AND DETAILS) ===
    render_plant_status(current_plant)
    
    # Footer
    st.divider()
    st.caption("🌍 GreenMorphism - Urban Garden Automation System")


def page_plants() -> None:
    """Plants management page with professional gallery layout."""
    st.title("🌾 My Plants")
    st.markdown("Explore all plants in your urban garden. Barcelona's native species and urban resilience indicators.")
    st.divider()
    
    # Sidebar
    with st.sidebar:
        st.subheader("⚙️ Settings")
        if ARDUINO_MODE:
            st.success("✅ Arduino App Lab Mode")
        else:
            st.info("🧪 Local Testing Mode (Mock Data)")
        
        filter_type = st.radio(
            "Filter by:",
            ["All Plants", "Native Species", "Monitoring"]
        )
    
    st.markdown("### 🏡 Plant Gallery")
    
    # Display plants in a professional grid
    for idx, plant in enumerate(PLANTS):
        if idx % 2 == 0:
            col1, col2 = st.columns(2, gap="large")
        else:
            col1 = col2
        
        with (col1 if idx % 2 == 0 else col2):
            with st.container(border=True):
                # Plant header
                header_col1, header_col2 = st.columns([0.15, 0.85])
                
                with header_col1:
                    st.markdown(f"<div style='font-size: 2.5rem; text-align: center;'>{plant.emoji}</div>", unsafe_allow_html=True)
                
                with header_col2:
                    st.markdown(f"**{plant.name}**")
                    st.caption(plant.description)
                
                # Plant details
                st.markdown(f"**Sensors:** {len(plant.sensors)} active")
                st.markdown(f"**Type:** {'Native' if 'native' in plant.description.lower() else 'Monitoring'}")
                
                # View button
                if st.button(
                    f"📊 Monitor {plant.name.split('(')[0].strip()}",
                    key=f"btn_{plant.id}",
                    use_container_width=True,
                    type="primary"
                ):
                    st.session_state.current_plant_id = plant.id
                    st.session_state.page = "Monitor"
                    st.rerun()
    
    st.divider()
    st.caption("🌍 GreenMorphism - Urban Garden Automation System")


if __name__ == "__main__":
    # Initialize page state
    if "page" not in st.session_state:
        st.session_state.page = "Monitor"
    
    # Professional top navigation
    st.markdown("---")
    nav_cols = st.columns([1, 1, 2], gap="small")
    
    with nav_cols[0]:
        if st.button(
            "📊 Monitor",
            use_container_width=True,
            type="primary" if st.session_state.page == "Monitor" else "secondary"
        ):
            st.session_state.page = "Monitor"
            st.rerun()
    
    with nav_cols[1]:
        if st.button(
            "🌾 Plants",
            use_container_width=True,
            type="primary" if st.session_state.page == "Plants" else "secondary"
        ):
            st.session_state.page = "Plants"
            st.rerun()
    
    st.markdown("---")
    
    # Render current page
    if st.session_state.page == "Monitor":
        page_monitor()
    elif st.session_state.page == "Plants":
        page_plants()

