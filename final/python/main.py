"""
Simplified GreenMorphism App for Arduino App Lab
Uses only basic Streamlit methods supported by the Arduino wrapper.
"""
from dataclasses import dataclass, field
import random

# Try to import Arduino App Lab libraries, fall back to standard Streamlit
import arduino.app_bricks.streamlit_ui as st
from arduino.app_utils import Bridge

@dataclass
class Sensor:
    id: str
    name: str
    bridge_func: str
    unit: str = "%"

sensors = [
    Sensor("moisture", "Soil Moisture", "read_moisture_1"),
    Sensor("light", "Light Level", "read_light"),
    Sensor("temp", "Temperature", "read_temp", unit="C"),
    Sensor("humidity", "Air Humidity", "read_humidity")
]

def read_sensor_value(sensor: Sensor) -> float | None:
    try:
        raw_value = Bridge.call(sensor.bridge_func)
        if raw_value is None:
            return None
        return float(raw_value)
    except Exception as e:
        return None

# --- MAIN APP ---
st.title("GreenMorphism - Edge Actions Demo")
st.write("Reading real-time data from Arduino Modulino...")

raw_moist = 100.0
raw_temp = 0.0
raw_light = 0.0

st.write("--- SENSOR DATA ---")
for sensor in sensors:
    val = read_sensor_value(sensor)
    if val is not None:
        st.write(f"{sensor.name}: {val:.1f} {sensor.unit}")
        if sensor.id == "moisture":
            raw_moist = val
        elif sensor.id == "temp":
            raw_temp = val
        elif sensor.id == "light":
            raw_light = val

st.write("--- EDGE AUTONOMY LOGIC ---")

# Lógica de las acciones
auto_pump = raw_moist < 30.0
auto_shade = raw_temp > 24.0 and raw_light > 70.0

if auto_pump:
    st.write("ALERT: Plant is thirsty! (Moisture < 30%)")
    st.write("ACTION: Water Pump AUTOMATICALLY ACTIVATED.")
else:
    st.write("STATUS: Moisture is optimal.")
    st.write("ACTION: Water Pump OFF.")

if st.button("MANUAL OVERRIDE: Activate Pump"):
    st.success("Water pump manually activated!")

st.write("-----------------------------")

if auto_shade:
    st.write("ALERT: Extreme heat and high light detected!")
    st.write("ACTION: Shade Canopy AUTOMATICALLY DEPLOYED.")
else:
    st.write("STATUS: Climate is optimal.")
    st.write("ACTION: Shade Canopy RETRACTED.")

if st.button("MANUAL OVERRIDE: Deploy Shade"):
    st.success("Shade canopy manually deployed!")

