/*MIGHT BE USED LATER

 * GreenMorphism Arduino Sensor Reader
 * 
 * This sketch reads garden sensors and communicates with the Python dashboard
 * via serial protocol.
 * 
 * Sensor Mapping (adjust pins to match your setup):
 * - Pin A0: Soil Moisture Sensor 1
 * - Pin A1: Soil Moisture Sensor 2 
 * - Pin A2: Light Level Sensor
 * - Pin 2:  DHT22 (Temperature & Humidity)
 * 
 * Protocol:
 * - Receives: "READ:sensor_id\n" (e.g., "READ:moisture_1\n")
 * - Responds: "raw_value\n" (0-1023 for analog, or calculated for DHT)
 */

#include "DHT.h"

// ===== PIN CONFIGURATION =====
#define MOISTURE_1_PIN A0
#define MOISTURE_2_PIN A1
#define LIGHT_PIN A2
#define DHT_PIN 2
#define DHT_TYPE DHT22

// ===== SENSOR SETUP =====
DHT dht(DHT_PIN, DHT_TYPE);

// ===== SERIAL BUFFER =====
const int BUFFER_SIZE = 32;
char buffer[BUFFER_SIZE];
int bufferIndex = 0;

// ===== SETUP =====
void setup() {
  Serial.begin(9600);
  dht.begin();
  delay(2000); // Wait for DHT to stabilize
  
  // Send ready signal
  Serial.println("READY");
}

// ===== MAIN LOOP =====
void loop() {
  // Check for incoming serial data
  if (Serial.available() > 0) {
    char c = Serial.read();
    
    if (c == '\n') {
      // Process command
      buffer[bufferIndex] = '\0';
      processCommand(buffer);
      bufferIndex = 0;
    } else if (c != '\r' && bufferIndex < BUFFER_SIZE - 1) {
      // Add character to buffer
      buffer[bufferIndex++] = c;
    }
  }
}

// ===== COMMAND PROCESSOR =====
void processCommand(const char* cmd) {
  // Expected format: "READ:sensor_id"
  if (strncmp(cmd, "READ:", 5) != 0) {
    Serial.println("ERROR");
    return;
  }
  
  const char* sensor_id = cmd + 5; // Skip "READ:"
  int value = readSensor(sensor_id);
  
  Serial.println(value);
}

// ===== SENSOR READING LOGIC =====
int readSensor(const char* sensor_id) {
  // Soil Moisture Sensors
  if (strcmp(sensor_id, "moisture_1") == 0) {
    return analogRead(MOISTURE_1_PIN);
  }
  
  if (strcmp(sensor_id, "moisture_2") == 0) {
    return analogRead(MOISTURE_2_PIN);
  }
  
  // Light Sensor
  if (strcmp(sensor_id, "light_1") == 0) {
    return analogRead(LIGHT_PIN);
  }
  
  // Temperature Sensor (DHT22)
  if (strcmp(sensor_id, "temp_1") == 0) {
    float temp = dht.readTemperature();
    if (isnan(temp)) {
      return 0; // Error reading
    }
    // Scale temperature to 0-1023 range (assuming -10°C to +50°C)
    // This gives the Python side raw data it can convert back
    int scaled = map(temp * 10, -100, 500, 0, 1023);
    return constrain(scaled, 0, 1023);
  }
  
  // Humidity Sensor (DHT22)
  if (strcmp(sensor_id, "humidity_1") == 0) {
    float humidity = dht.readHumidity();
    if (isnan(humidity)) {
      return 0; // Error reading
    }
    // Scale humidity to 0-1023 range (0-100%)
    int scaled = map(humidity * 10, 0, 1000, 0, 1023);
    return constrain(scaled, 0, 1023);
  }
  
  // Unknown sensor
  return -1;
}
