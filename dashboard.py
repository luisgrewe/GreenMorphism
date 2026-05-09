"""
Smart Garden Dashboard - Real-time monitoring via Streamlit.
Optimized for Arduino App Lab 0.7.0
"""
from datetime import datetime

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

st.title("🌱 Smart Garden Control Center")
st.write("Monitor your garden's health in real time.")


def read_sensor_value(sensor_name: str) -> float | None:
    """
    Read a sensor value using the Arduino Bridge.
    
    Args:
        sensor_name: Name of sensor function (e.g., "read_moisture", "read_light")
        
    Returns:
        Sensor value (0-100 percentage), or None if error.
    """
    try:
        raw_value = Bridge.call(sensor_name)
        if raw_value is None:
            return None
        # Convert raw 0-1023 to percentage 0-100
        return (raw_value / 1023.0) * 100
    except Exception as e:
        st.error(f"Error reading {sensor_name}: {e}")
        return None


def render_sensor_metric(label: str, emoji: str, sensor_func: str) -> None:
    """Render a single sensor metric."""
    value = read_sensor_value(sensor_func)
    if value is None:
        st.warning(f"Could not read {label}")
        return

    metric_label = f"{emoji} {label}"
    metric_value = f"{value:.1f} %"
    st.metric(label=metric_label, value=metric_value)


def render_garden_status() -> None:
    """Render overall garden status and recommendations."""
    moisture_1 = read_sensor_value("read_moisture_1")
    moisture_2 = read_sensor_value("read_moisture_2")

    if moisture_1 is None and moisture_2 is None:
        st.info("No moisture sensors available.")
        return

    # Calculate average moisture from available sensors
    moisture_values = [m for m in [moisture_1, moisture_2] if m is not None]
    avg_moisture = sum(moisture_values) / len(moisture_values) if moisture_values else 0

    st.divider()
    st.subheader("🌿 Garden Status")

    if avg_moisture < 25:
        st.error("⚠️ **Critical:** Soil is very dry! Your plants need water urgently.")
    elif avg_moisture < 40:
        st.warning("⚠️ **Warning:** Soil moisture is low. Consider watering soon.")
    elif avg_moisture > 85:
        st.warning("⚠️ **Warning:** Soil is very wet. Risk of root rot or fungal disease.")
    elif avg_moisture > 70:
        st.warning("⚠️ **Caution:** Soil moisture is high. Check drainage.")
    else:
        st.success("✅ **Excellent:** Soil moisture is in the optimal range!")

    st.info(f"📊 Average soil moisture: **{avg_moisture:.1f}%**")


def main() -> None:
    """Main dashboard logic."""
    # Sidebar controls
    with st.sidebar:
        st.subheader("⚙️ Settings")
        st.slider(
            "Auto-refresh interval (seconds)",
            min_value=5,
            max_value=60,
            value=10,
        )
        st.write(f"Last updated: {datetime.now().strftime('%H:%M:%S')}")
        
        if ARDUINO_MODE:
            st.success("✅ Arduino App Lab Mode (connected to hardware)")
        else:
            st.info("🧪 Local Testing Mode (mock sensor data)")

    # Main dashboard
    if st.button("🔄 Refresh Sensor Data", type="primary", use_container_width=True):
        st.rerun()

    # Display primary sensors in columns
    cols = st.columns(3)
    
    with cols[0]:
        render_sensor_metric("Soil Moisture 1", "💧", "read_moisture_1")
    
    with cols[1]:
        render_sensor_metric("Light Level", "☀️", "read_light")
    
    with cols[2]:
        render_sensor_metric("Temperature", "🌡️", "read_temp")

    # Display additional sensors
    st.subheader("📊 Additional Sensors")
    extra_cols = st.columns(2)
    
    with extra_cols[0]:
        render_sensor_metric("Soil Moisture 2", "💧", "read_moisture_2")
    
    with extra_cols[1]:
        render_sensor_metric("Humidity", "💨", "read_humidity")

    # Status and recommendations
    render_garden_status()

    # Footer
    st.divider()
    st.caption("GreenMorphism - Smart Garden Automation")


if __name__ == "__main__":
    main()
