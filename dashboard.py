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
            """Mock Bridge for local testing (returns mock sensor values)."""
            import random
            return random.randint(300, 800)

# Page configuration
st.set_page_config(
    page_title="🌱 Smart Garden",
    layout="wide",
    initial_sidebar_state="expanded",
)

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
    """Render a single sensor metric with status."""
    value = read_sensor_value(sensor)
    if value is None:
        st.warning(f"Could not read {sensor.name}")
        return

    metric_label = f"{sensor.emoji} {sensor.name}"
    metric_value = f"{value:.1f} {sensor.unit}"
    
    st.metric(label=metric_label, value=metric_value)


def render_plant_status(plant: Plant) -> None:
    """Render overall plant status with all sensor recommendations."""
    st.divider()
    st.subheader(f"{plant.emoji} {plant.name} Status")
    
    all_readings = {}
    critical_alerts = []
    critical_recommendations = []
    warnings = []
    warning_recommendations = []
    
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
    
    # === ACTIONS SECTION ===
    all_recommendations = critical_recommendations + warning_recommendations
    if all_recommendations:
        st.markdown("---")
        st.markdown("## 🎯 **RECOMMENDED ACTIONS**")
        
        # Create action list with priority indicators
        if critical_recommendations:
            st.markdown("### 🚨 Urgent Actions (Critical)")
            for i, rec in enumerate(critical_recommendations, 1):
                st.markdown(f"**{i}.** {rec}")
        
        if warning_recommendations:
            st.markdown("### ⚠️ Recommended Actions (Warnings)")
            for i, rec in enumerate(warning_recommendations, 1):
                st.markdown(f"**{i}.** {rec}")
        
        st.markdown("---")
    
    # === SENSOR STATUS SECTION ===
    if critical_alerts or warnings:
        if critical_alerts:
            st.markdown("### 🚨 Critical Alerts")
            for alert in critical_alerts:
                st.error(alert)
        
        if warnings:
            st.markdown("### ⚠️ Warnings")
            for warning in warnings:
                st.warning(warning)
    
    # === HEALTH STATUS ===
    if not critical_alerts and not warnings and all_readings:
        st.success(f"✅ **All systems optimal for {plant.name}!**")
    
    # Summary metrics
    if all_readings:
        st.info(f"📊 {plant.name} Health: {len([v for v in all_readings.values() if v])} sensors monitored")


def page_monitor() -> None:
    """Monitor page - display plant sensors and status."""
    st.title("🌱 Smart Garden Control Center")
    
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
        st.slider(
            "Auto-refresh interval (seconds)",
            min_value=5,
            max_value=60,
            value=10,
        )
        st.write(f"Last updated: {datetime.now().strftime('%H:%M:%S')}")
        
        if ARDUINO_MODE:
            st.success("✅ Arduino App Lab Mode")
        else:
            st.info("🧪 Local Testing Mode")
    
    # Get current plant
    current_plant = get_plant_by_id(st.session_state.current_plant_id)
    if not current_plant:
        st.error("Plant not found!")
        return
    
    # Display plant header
    st.write(f"## {current_plant.emoji} {current_plant.name}")
    st.write(f"*{current_plant.description}*")
    
    # Refresh button
    if st.button("🔄 Refresh Sensor Data", type="primary", use_container_width=True):
        st.rerun()
    
    # Display sensors in columns
    if current_plant.sensors:
        cols = st.columns(min(3, len(current_plant.sensors)))
        for i, sensor in enumerate(current_plant.sensors):
            with cols[i % len(cols)]:
                render_sensor_metric(sensor)
    
    # Display status and recommendations
    render_plant_status(current_plant)
    
    # Footer
    st.divider()
    st.caption("GreenMorphism - Smart Garden Automation")


def page_plants() -> None:
    """Plants management page."""
    st.title("🌾 My Plants")
    st.write("Overview of all plants in your garden.")
    
    # Sidebar
    with st.sidebar:
        st.subheader("⚙️ Settings")
        if ARDUINO_MODE:
            st.success("✅ Arduino App Lab Mode")
        else:
            st.info("🧪 Local Testing Mode")
    
    # Display all plants
    for plant in PLANTS:
        with st.container(border=True):
            col1, col2 = st.columns([1, 3])
            
            with col1:
                st.markdown(f"## {plant.emoji}")
            
            with col2:
                st.subheader(plant.name)
                st.write(plant.description)
                st.write(f"**Sensors:** {len(plant.sensors)}")
                
                if st.button(f"View {plant.name}", key=f"btn_{plant.id}"):
                    st.session_state.current_plant_id = plant.id
                    st.session_state.page = "Monitor"
                    st.rerun()
    
    st.divider()
    st.caption("GreenMorphism - Smart Garden Automation")


if __name__ == "__main__":
    # Page navigation
    if "page" not in st.session_state:
        st.session_state.page = "Monitor"
    
    # Top navigation
    nav_cols = st.columns(2)
    with nav_cols[0]:
        if st.button(f"📊 Monitor", use_container_width=True, 
                     type="primary" if st.session_state.page == "Monitor" else "secondary"):
            st.session_state.page = "Monitor"
            st.rerun()
    with nav_cols[1]:
        if st.button(f"🌾 My Plants", use_container_width=True,
                     type="primary" if st.session_state.page == "Plants" else "secondary"):
            st.session_state.page = "Plants"
            st.rerun()
    
    st.divider()
    
    # Render current page
    if st.session_state.page == "Monitor":
        page_monitor()
    elif st.session_state.page == "Plants":
        page_plants()

