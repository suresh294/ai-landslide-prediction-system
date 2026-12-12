#include <WiFi.h>
#include <HTTPClient.h>
#include <Wire.h>
#include <MPU6050.h>

MPU6050 mpu;

// WiFi Details
const char* ssid = "YOUR_WIFI_NAME";
const char* password = "YOUR_WIFI_PASSWORD";

// Flask Server URL
String serverName = "http://YOUR_SERVER_IP:5000/update";

// Soil Sensor Pin
#define SOIL_PIN 34

void setup() {

  Serial.begin(115200);

  // MPU6050 I2C Pins
  Wire.begin(14, 15);

  // Initialize MPU6050
  mpu.initialize();

  if (mpu.testConnection()) {
    Serial.println("MPU6050 Connected");
  } else {
    Serial.println("MPU6050 Connection Failed");
  }

  // Connect WiFi
  WiFi.begin(ssid, password);

  Serial.print("Connecting WiFi");

  while (WiFi.status() != WL_CONNECTED) {
    delay(1000);
    Serial.print(".");
  }

  Serial.println("\nWiFi Connected");
}

void loop() {

  // Read Soil Moisture
  int soilValue = analogRead(SOIL_PIN);

  // Read MPU6050
  int16_t ax, ay, az;
  int16_t gx, gy, gz;

  mpu.getMotion6(&ax, &ay, &az, &gx, &gy, &gz);

  // Calculate Tilt
  float tilt = ay / 16384.0;

  Serial.println("---------------");

  Serial.print("Soil: ");
  Serial.println(soilValue);

  Serial.print("Tilt: ");
  Serial.println(tilt);

  // Send to Flask
  if (WiFi.status() == WL_CONNECTED) {

    HTTPClient http;

    String url = serverName +
                 "?soil=" + String(soilValue) +
                 "&tilt=" + String(tilt);

    http.begin(url);

    int httpCode = http.GET();

    Serial.print("HTTP Response: ");
    Serial.println(httpCode);

    http.end();
  }

  delay(5000);
}