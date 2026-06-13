// ============================================================================
// Smart Home Energy Monitoring System - ESP32 Arduino Code
// ============================================================================
//
// Hardware Requirements:
//   - ESP32 Development Board (ESP32-WROOM-32)
//   - ACS712 Current Sensor (30A module)
//   - ZMPT101B Voltage Sensor Module
//   - 0.96" OLED Display (SSD1306, I2C)
//   - 5V Relay Module (single channel)
//   - Active Buzzer Module
//   - Red LED + 220Ω resistor
//   - Green LED + 220Ω resistor
//   - Jumper wires and breadboard
//
// Wiring Summary:
//   ACS712 OUT   → ESP32 GPIO36 (VP, ADC1_CH0)
//   ZMPT101B OUT → ESP32 GPIO39 (VN, ADC1_CH3)
//   OLED SDA     → ESP32 GPIO21
//   OLED SCL     → ESP32 GPIO22
//   Relay IN     → ESP32 GPIO26
//   Buzzer       → ESP32 GPIO25
//   Red LED      → ESP32 GPIO27 (via 220Ω resistor)
//   Green LED    → ESP32 GPIO14 (via 220Ω resistor)
//
// Libraries Required (install via Arduino Library Manager):
//   - WiFi (built-in with ESP32)
//   - HTTPClient (built-in with ESP32)
//   - Wire (built-in)
//   - Adafruit SSD1306
//   - Adafruit GFX Library
//
// ============================================================================

#include <WiFi.h>
#include <HTTPClient.h>
#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>
#include <math.h>

// ============================================================================
// CONFIGURATION - Update these values for your setup
// ============================================================================

// Wi-Fi Credentials
const char* WIFI_SSID     = "YOUR_WIFI_SSID";
const char* WIFI_PASSWORD = "YOUR_WIFI_PASSWORD";

// ThingSpeak Configuration
const char* THINGSPEAK_API_KEY = "YOUR_WRITE_API_KEY";
const char* THINGSPEAK_SERVER  = "http://api.thingspeak.com/update";

// Electricity Rate (₹ per kWh)
const float ELECTRICITY_RATE = 8.0;

// Alert Thresholds (Watts)
const float POWER_WARNING_THRESHOLD  = 2000.0;   // Warning level
const float POWER_CRITICAL_THRESHOLD = 3500.0;    // Critical/Overload level

// Sensor Calibration Constants
// Adjust these based on your specific sensor readings
const float ACS712_SENSITIVITY = 0.066;  // 66mV/A for 30A module
const float ACS712_OFFSET      = 2.5;    // Midpoint voltage (no current)
const float VOLTAGE_CALIBRATION = 230.0; // Calibrate with a multimeter

// Reading interval (milliseconds)
const unsigned long READING_INTERVAL = 2000;  // 2 seconds

// ============================================================================
// PIN DEFINITIONS
// ============================================================================

// Analog input pins (ADC1 only - ADC2 conflicts with WiFi)
#define CURRENT_SENSOR_PIN  36   // GPIO36 (VP) - ACS712 output
#define VOLTAGE_SENSOR_PIN  39   // GPIO39 (VN) - ZMPT101B output

// Digital output pins
#define RELAY_PIN           26   // Relay control
#define BUZZER_PIN          25   // Buzzer for alerts
#define LED_RED_PIN         27   // Red LED - alert indicator
#define LED_GREEN_PIN       14   // Green LED - normal indicator

// OLED Display
#define SCREEN_WIDTH        128
#define SCREEN_HEIGHT       64
#define OLED_RESET          -1   // No reset pin
#define OLED_ADDRESS        0x3C // I2C address

// ============================================================================
// GLOBAL VARIABLES
// ============================================================================

// Display object
Adafruit_SSD1306 display(SCREEN_WIDTH, SCREEN_HEIGHT, &Wire, OLED_RESET);

// Energy tracking variables
float totalEnergyKWh   = 0.0;   // Cumulative energy consumption
float totalCost        = 0.0;   // Cumulative cost
unsigned long lastReadingTime = 0;
int readingCount       = 0;

// Alert state
String currentAlertStatus = "NORMAL";

// ============================================================================
// SETUP FUNCTION
// ============================================================================

void setup() {
  // Initialize serial communication for debugging
  Serial.begin(115200);
  delay(1000);
  
  Serial.println();
  Serial.println("============================================");
  Serial.println("  Smart Home Energy Monitoring System");
  Serial.println("  ESP32 Hardware Implementation v1.0");
  Serial.println("============================================");

  // --- Initialize Pin Modes ---
  pinMode(RELAY_PIN, OUTPUT);
  pinMode(BUZZER_PIN, OUTPUT);
  pinMode(LED_RED_PIN, OUTPUT);
  pinMode(LED_GREEN_PIN, OUTPUT);

  // Set initial states
  digitalWrite(RELAY_PIN, LOW);      // Relay OFF
  digitalWrite(BUZZER_PIN, LOW);     // Buzzer OFF
  digitalWrite(LED_RED_PIN, LOW);    // Red LED OFF
  digitalWrite(LED_GREEN_PIN, HIGH); // Green LED ON (normal)

  // --- Configure ADC ---
  // ESP32 ADC is 12-bit (0-4095) with default 3.3V reference
  analogReadResolution(12);
  analogSetAttenuation(ADC_11db);  // Full 0-3.3V range

  // --- Initialize OLED Display ---
  Serial.print("  Initializing OLED display... ");
  if (display.begin(SSD1306_SWITCHCAPVCC, OLED_ADDRESS)) {
    Serial.println("OK");
    display.clearDisplay();
    display.setTextSize(1);
    display.setTextColor(SSD1306_WHITE);
    display.setCursor(0, 0);
    display.println("Energy Monitor");
    display.println("Starting...");
    display.display();
  } else {
    Serial.println("FAILED! Check wiring.");
    // Continue without display - not critical
  }

  // --- Connect to WiFi ---
  Serial.print("  Connecting to WiFi: ");
  Serial.println(WIFI_SSID);

  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);

  int wifiTimeout = 20;  // 20 second timeout
  while (WiFi.status() != WL_CONNECTED && wifiTimeout > 0) {
    delay(1000);
    Serial.print(".");
    wifiTimeout--;
  }

  if (WiFi.status() == WL_CONNECTED) {
    Serial.println();
    Serial.print("  Connected! IP: ");
    Serial.println(WiFi.localIP());
  } else {
    Serial.println();
    Serial.println("  WiFi connection failed. Running offline.");
  }

  Serial.println("============================================");
  Serial.println("  System ready. Starting monitoring...");
  Serial.println("============================================");
  Serial.println();

  lastReadingTime = millis();
}

// ============================================================================
// MAIN LOOP
// ============================================================================

void loop() {
  unsigned long currentTime = millis();

  // Take a reading at specified intervals
  if (currentTime - lastReadingTime >= READING_INTERVAL) {
    
    // --- Step 1: Read Sensors ---
    float voltage = readVoltage();
    float current = readCurrent();

    // --- Step 2: Calculate Power ---
    float power = voltage * current;  // P = V × I

    // --- Step 3: Calculate Energy ---
    // Time elapsed since last reading (in hours)
    float timeHours = (currentTime - lastReadingTime) / 3600000.0;
    float energyKWh = (power * timeHours) / 1000.0;  // Convert Wh to kWh
    
    totalEnergyKWh += energyKWh;
    
    // --- Step 4: Calculate Cost ---
    float cost = energyKWh * ELECTRICITY_RATE;
    totalCost += cost;

    // --- Step 5: Check Alerts ---
    checkAlerts(power);

    // --- Step 6: Update Display ---
    updateDisplay(voltage, current, power, totalEnergyKWh, totalCost);

    // --- Step 7: Print to Serial ---
    printReading(voltage, current, power, totalEnergyKWh, totalCost);

    // --- Step 8: Upload to ThingSpeak ---
    if (WiFi.status() == WL_CONNECTED) {
      uploadToThingSpeak(voltage, current, power, totalEnergyKWh, totalCost);
    }

    readingCount++;
    lastReadingTime = currentTime;
  }
}

// ============================================================================
// SENSOR READING FUNCTIONS
// ============================================================================

/**
 * Read RMS voltage from ZMPT101B voltage sensor.
 * 
 * The ZMPT101B outputs a sine wave proportional to the AC voltage.
 * We sample multiple points to calculate the RMS value.
 * 
 * Returns: RMS voltage in Volts
 */
float readVoltage() {
  long sumSquared = 0;
  int numSamples = 200;  // Sample over ~1 AC cycle at 50Hz

  for (int i = 0; i < numSamples; i++) {
    int rawValue = analogRead(VOLTAGE_SENSOR_PIN);
    
    // Convert to voltage (0-3.3V range, 12-bit ADC)
    float sensorVoltage = (rawValue / 4095.0) * 3.3;
    
    // Remove DC offset (midpoint is ~1.65V)
    float centered = sensorVoltage - 1.65;
    
    sumSquared += centered * centered * 1000000;  // Scale up for precision
    delayMicroseconds(100);  // ~200 samples over 20ms (one 50Hz cycle)
  }

  // Calculate RMS
  float rmsRaw = sqrt(sumSquared / (float)numSamples) / 1000.0;
  
  // Calibrate to actual voltage
  // Adjust the multiplier based on your sensor's turns ratio
  float voltage = rmsRaw * VOLTAGE_CALIBRATION;
  
  // Clamp to reasonable range
  if (voltage < 10.0) voltage = 0.0;  // Noise floor
  if (voltage > 300.0) voltage = 300.0;  // Max reasonable voltage
  
  return voltage;
}

/**
 * Read RMS current from ACS712 current sensor.
 * 
 * The ACS712 outputs a voltage proportional to the current flowing
 * through it. At 0A, it outputs VCC/2 (2.5V). Each Amp changes
 * the output by 66mV (for 30A module).
 * 
 * Returns: RMS current in Amperes
 */
float readCurrent() {
  long sumSquared = 0;
  int numSamples = 200;

  for (int i = 0; i < numSamples; i++) {
    int rawValue = analogRead(CURRENT_SENSOR_PIN);
    
    // Convert to voltage (0-3.3V range)
    float sensorVoltage = (rawValue / 4095.0) * 3.3;
    
    // Remove DC offset (ACS712 zero-current output is ~2.5V)
    // Note: With ESP32's 3.3V ADC, you may need a voltage divider
    float centered = sensorVoltage - ACS712_OFFSET;
    
    sumSquared += centered * centered * 1000000;
    delayMicroseconds(100);
  }

  // Calculate RMS current
  float rmsVoltage = sqrt(sumSquared / (float)numSamples) / 1000.0;
  float current = rmsVoltage / ACS712_SENSITIVITY;
  
  // Clamp to reasonable range
  if (current < 0.05) current = 0.0;  // Noise floor
  if (current > 30.0) current = 30.0;  // Max sensor range
  
  return current;
}

// ============================================================================
// ALERT FUNCTIONS
// ============================================================================

/**
 * Check power consumption against thresholds and trigger alerts.
 * 
 * Alert Levels:
 *   NORMAL   - Power below warning threshold
 *   WARNING  - Power above warning threshold
 *   CRITICAL - Power above critical threshold (buzzer activates)
 */
void checkAlerts(float power) {
  if (power >= POWER_CRITICAL_THRESHOLD) {
    // CRITICAL: Overload condition
    currentAlertStatus = "CRITICAL";
    digitalWrite(LED_RED_PIN, HIGH);    // Red LED ON
    digitalWrite(LED_GREEN_PIN, LOW);   // Green LED OFF
    
    // Buzzer alarm: 3 short beeps
    for (int i = 0; i < 3; i++) {
      digitalWrite(BUZZER_PIN, HIGH);
      delay(100);
      digitalWrite(BUZZER_PIN, LOW);
      delay(100);
    }
    
    Serial.println("  *** CRITICAL OVERLOAD ALERT! ***");
    
  } else if (power >= POWER_WARNING_THRESHOLD) {
    // WARNING: High consumption
    currentAlertStatus = "WARNING";
    digitalWrite(LED_RED_PIN, HIGH);    // Red LED ON (blinking)
    digitalWrite(LED_GREEN_PIN, LOW);   // Green LED OFF
    
    // Single buzzer beep
    digitalWrite(BUZZER_PIN, HIGH);
    delay(50);
    digitalWrite(BUZZER_PIN, LOW);
    
    Serial.println("  ** HIGH CONSUMPTION WARNING **");
    
  } else {
    // NORMAL: Everything fine
    currentAlertStatus = "NORMAL";
    digitalWrite(LED_RED_PIN, LOW);     // Red LED OFF
    digitalWrite(LED_GREEN_PIN, HIGH);  // Green LED ON
    digitalWrite(BUZZER_PIN, LOW);      // Buzzer OFF
  }
}

// ============================================================================
// DISPLAY FUNCTION
// ============================================================================

/**
 * Update the OLED display with current readings.
 * 
 * Layout:
 *   Line 1: "Energy Monitor" (title)
 *   Line 2: Voltage and Current
 *   Line 3: Power
 *   Line 4: Energy (kWh)
 *   Line 5: Cost
 *   Line 6: Alert Status
 */
void updateDisplay(float voltage, float current, float power,
                   float energy, float cost) {
  display.clearDisplay();
  display.setTextSize(1);
  display.setTextColor(SSD1306_WHITE);

  // Title
  display.setCursor(0, 0);
  display.println("== Energy Monitor ==");
  
  // Voltage & Current
  display.setCursor(0, 12);
  display.print("V:");
  display.print(voltage, 1);
  display.print("V  I:");
  display.print(current, 2);
  display.println("A");

  // Power
  display.setCursor(0, 24);
  display.print("Power: ");
  display.print(power, 1);
  display.println("W");

  // Energy
  display.setCursor(0, 36);
  display.print("Energy: ");
  display.print(energy, 4);
  display.println(" kWh");

  // Cost
  display.setCursor(0, 48);
  display.print("Cost: Rs.");
  display.println(cost, 2);

  // Alert indicator
  if (currentAlertStatus == "CRITICAL") {
    display.setCursor(90, 0);
    display.print("[!CRIT]");
  } else if (currentAlertStatus == "WARNING") {
    display.setCursor(90, 0);
    display.print("[WARN]");
  }

  display.display();
}

// ============================================================================
// SERIAL OUTPUT
// ============================================================================

/**
 * Print a formatted reading to the Serial Monitor.
 */
void printReading(float voltage, float current, float power,
                  float energy, float cost) {
  Serial.print("  [");
  Serial.print(readingCount + 1);
  Serial.print("] ");
  Serial.print("V: ");
  Serial.print(voltage, 2);
  Serial.print("V | I: ");
  Serial.print(current, 3);
  Serial.print("A | P: ");
  Serial.print(power, 2);
  Serial.print("W | E: ");
  Serial.print(energy, 6);
  Serial.print(" kWh | Cost: Rs.");
  Serial.print(cost, 2);
  Serial.print(" | ");
  Serial.println(currentAlertStatus);
}

// ============================================================================
// THINGSPEAK UPLOAD
// ============================================================================

/**
 * Upload reading data to ThingSpeak cloud platform.
 * 
 * ThingSpeak Fields:
 *   field1 = Voltage (V)
 *   field2 = Current (A)
 *   field3 = Power (W)
 *   field4 = Energy (kWh)
 *   field5 = Cost (₹)
 *   field6 = Alert Status (0=Normal, 1=Warning, 2=Critical)
 */
void uploadToThingSpeak(float voltage, float current, float power,
                        float energy, float cost) {
  HTTPClient http;

  // Build URL with parameters
  String url = String(THINGSPEAK_SERVER);
  url += "?api_key=" + String(THINGSPEAK_API_KEY);
  url += "&field1=" + String(voltage, 2);
  url += "&field2=" + String(current, 4);
  url += "&field3=" + String(power, 2);
  url += "&field4=" + String(energy, 6);
  url += "&field5=" + String(cost, 2);

  // Convert alert status to number
  int alertNum = 0;
  if (currentAlertStatus == "WARNING") alertNum = 1;
  if (currentAlertStatus == "CRITICAL") alertNum = 2;
  url += "&field6=" + String(alertNum);

  http.begin(url);
  int httpCode = http.GET();

  if (httpCode > 0) {
    if (httpCode == HTTP_CODE_OK) {
      // Upload successful
    } else {
      Serial.print("  ThingSpeak error: ");
      Serial.println(httpCode);
    }
  } else {
    Serial.println("  ThingSpeak connection failed");
  }

  http.end();
}

// ============================================================================
// RELAY CONTROL
// ============================================================================

/**
 * Control the relay module to switch an appliance ON or OFF.
 * 
 * The relay acts as an electrically-controlled switch. When activated,
 * it connects the appliance to the power supply.
 * 
 * Args:
 *   state: true = ON (relay energized), false = OFF
 */
void controlRelay(bool state) {
  digitalWrite(RELAY_PIN, state ? HIGH : LOW);
  Serial.print("  Relay: ");
  Serial.println(state ? "ON" : "OFF");
}

/**
 * Emergency shutdown: Turn off relay if overload is detected.
 * Call this function if you want automatic load disconnection.
 */
void emergencyShutdown() {
  controlRelay(false);  // Disconnect load
  
  // Continuous alarm
  for (int i = 0; i < 10; i++) {
    digitalWrite(BUZZER_PIN, HIGH);
    digitalWrite(LED_RED_PIN, HIGH);
    delay(200);
    digitalWrite(BUZZER_PIN, LOW);
    digitalWrite(LED_RED_PIN, LOW);
    delay(200);
  }
  
  Serial.println("  !!! EMERGENCY SHUTDOWN - Load disconnected !!!");
}
