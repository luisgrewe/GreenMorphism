// SPDX-FileCopyrightText: Copyright (C) ARDUINO SRL (http://www.arduino.cc)
//
// SPDX-License-Identifier: MPL-2.0

#include <Arduino_Modulino.h>
#include <Arduino_RouterBridge.h>

// Create object instance
ModulinoThermo thermo;

void setup() {
  Bridge.begin();

  // Initialize Modulino I2C communication
  Modulino.begin(Wire1);
  // Detect and connect to temperature/humidity sensor module
  thermo.begin();

  // Provide sensor functions to the Python side
  Bridge.provide("read_temp", []() {
    float celsius = thermo.getTemperature();
    return String(celsius);
  });

  Bridge.provide("read_humidity", []() {
    float humidity = thermo.getHumidity();
    return String(humidity);
  });

  Bridge.provide("read_moisture_1", []() {
    // Mock value since ModulinoThermo only measures Temp/Humidity
    return String(45.0);
  });

  Bridge.provide("read_light", []() {
    // Mock value
    return String(80.0);
  });
}

void loop() {
  // Bridge.poll() not strictly needed or depends on the RouterBridge version,
  // but we can delay slightly to yield to the RTOS/background tasks.
  delay(10);
}

