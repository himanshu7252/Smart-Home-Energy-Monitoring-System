# 🔧 Hardware Guide — Smart Home Energy Monitoring System

## Components Required

| # | Component | Specification | Quantity | Approx. Cost (₹) |
|---|-----------|--------------|----------|-------------------|
| 1 | ESP32 Dev Board | ESP32-WROOM-32 | 1 | ₹450 |
| 2 | ACS712 Current Sensor | 30A Module | 1 | ₹120 |
| 3 | ZMPT101B Voltage Sensor | AC Voltage Module | 1 | ₹150 |
| 4 | Relay Module | 5V Single-Channel | 1 | ₹50 |
| 5 | OLED Display | 0.96" SSD1306 I2C | 1 | ₹180 |
| 6 | Active Buzzer | 5V Active Buzzer | 1 | ₹15 |
| 7 | Red LED | 5mm, with 220Ω resistor | 1 | ₹5 |
| 8 | Green LED | 5mm, with 220Ω resistor | 1 | ₹5 |
| 9 | Breadboard | 830-point | 1 | ₹80 |
| 10 | Jumper Wires | Male-Male, Male-Female | 20 | ₹50 |
| 11 | USB Cable | Micro-USB (for ESP32) | 1 | ₹50 |
| | **Total** | | | **~₹1155** |

---

## Component Explanations

### 1. ESP32 Microcontroller

**What it is:** A powerful 32-bit microcontroller with built-in Wi-Fi and Bluetooth, made by Espressif Systems.

**Why we use it:**
- Built-in **Wi-Fi** for cloud connectivity (no external module needed)
- **Dual-core** processor — can handle sensor reading and Wi-Fi simultaneously
- **ADC (Analog-to-Digital Converter)** — can read analog sensor values
- **Low cost** and widely available
- Arduino IDE support for easy programming

**Key Specifications:**
- Processor: Xtensa LX6 240MHz dual-core
- Memory: 520KB SRAM
- Flash: 4MB
- Wi-Fi: 802.11 b/g/n
- ADC: 12-bit resolution (0-4095)
- Operating Voltage: 3.3V

### 2. ACS712 Current Sensor (30A)

**What it is:** A Hall-effect current sensor that measures the current flowing through a wire and outputs a proportional voltage.

**How it works:**
1. The load wire passes through the sensor's internal conductor
2. Current creates a magnetic field (Hall Effect)
3. The sensor converts this to a voltage signal
4. **At 0A**: Output = VCC/2 = 2.5V
5. **Sensitivity**: 66mV per Ampere (for 30A variant)
6. **Range**: -30A to +30A

**Formula:**
```
Current (A) = (Sensor_Voltage - 2.5) / 0.066
```

### 3. ZMPT101B Voltage Sensor

**What it is:** A voltage transformer module that steps down high AC voltage to a safe level for the microcontroller to read.

**How it works:**
1. Input: AC mains voltage (220-240V)
2. The transformer steps it down to a safe AC signal (~3.3V peak)
3. ESP32 reads this with its ADC
4. Software converts back to actual voltage using calibration factor

**Safety Note:** ⚠️ This sensor handles mains voltage. Exercise extreme caution during wiring. Never touch live wires.

### 4. Relay Module

**What it is:** An electrically-controlled switch that allows the ESP32 (3.3V logic) to control high-voltage appliances (230V AC).

**How it works:**
1. ESP32 sends a HIGH/LOW signal to the relay input
2. The relay's electromagnetic coil activates/deactivates
3. This switches the AC appliance ON or OFF
4. Used for: automatic load disconnection during overload

### 5. OLED Display (SSD1306)

**What it is:** A small 0.96-inch organic LED display that shows readings locally without needing a computer.

**Shows:**
- Voltage and Current values
- Power consumption
- Total energy used
- Estimated cost
- Alert status

### 6. Buzzer

**What it is:** An active buzzer that produces a beeping sound for audible alerts.

**Alert Patterns:**
- **Warning**: Single short beep
- **Critical**: 3 rapid beeps
- **Emergency Shutdown**: 10 alternating beeps

### 7. LED Indicators

- **Green LED**: ON when system is operating normally
- **Red LED**: ON when alert is active (WARNING or CRITICAL)

---

## Wiring Diagram

### Complete Pin Mapping

```
┌──────────────────────────────────────────────────────┐
│                    ESP32 Pin Map                      │
├──────────────────────────────────────────────────────┤
│                                                      │
│   GPIO36 (VP)  ◄─── ACS712 OUT (Current Sensor)     │
│   GPIO39 (VN)  ◄─── ZMPT101B OUT (Voltage Sensor)   │
│   GPIO21 (SDA) ───► OLED SDA                         │
│   GPIO22 (SCL) ───► OLED SCL                         │
│   GPIO26       ───► Relay IN                         │
│   GPIO25       ───► Buzzer (+)                       │
│   GPIO27       ───► Red LED (+) via 220Ω             │
│   GPIO14       ───► Green LED (+) via 220Ω           │
│   3.3V         ───► ACS712 VCC, ZMPT101B VCC         │
│   5V (VIN)     ───► Relay VCC, OLED VCC              │
│   GND          ───► All component GNDs               │
│                                                      │
└──────────────────────────────────────────────────────┘
```

### ACS712 Current Sensor Wiring

```
ACS712 Module          ESP32
┌──────────┐          ┌──────┐
│ VCC      │──────────│ 3.3V │
│ GND      │──────────│ GND  │
│ OUT      │──────────│ VP   │ (GPIO36)
│          │          │      │
│ IP+  IP- │          │      │
│  │    │  │          └──────┘
│  │    │  │
│  └─AC─┘  │  ← Load wire passes through here
└──────────┘
```

**Important Notes:**
- The load wire (one of the two wires going to the appliance) passes through the IP+ and IP- terminals
- **Do NOT connect both wires** — only the live/hot wire goes through
- The sensor module already has filtering capacitors on board

### ZMPT101B Voltage Sensor Wiring

```
ZMPT101B Module        ESP32
┌──────────┐          ┌──────┐
│ VCC      │──────────│ 3.3V │
│ GND      │──────────│ GND  │
│ OUT      │──────────│ VN   │ (GPIO39)
│          │          │      │
│ AC-IN    │          └──────┘
│ (L)  (N) │
│  │    │  │
│  └─AC─┘  │  ← Connected to AC mains
└──────────┘
```

**⚠️ SAFETY WARNING:**
- This module connects to AC mains voltage (220-240V)
- **NEVER touch exposed connections when powered on**
- Always disconnect power before wiring
- Use insulated connectors and heat shrink tubing
- If you're unsure, **use the Python simulation instead**

### OLED Display (I2C) Wiring

```
OLED SSD1306           ESP32
┌──────────┐          ┌──────┐
│ VCC      │──────────│ 3.3V │ (or 5V, check module)
│ GND      │──────────│ GND  │
│ SDA      │──────────│ D21  │ (GPIO21)
│ SCL      │──────────│ D22  │ (GPIO22)
└──────────┘          └──────┘
```

### Relay Module Wiring

```
Relay Module           ESP32
┌──────────┐          ┌──────┐
│ VCC      │──────────│ 5V   │ (VIN pin)
│ GND      │──────────│ GND  │
│ IN       │──────────│ D26  │ (GPIO26)
│          │          └──────┘
│ COM ─────│─── AC Live wire (from wall)
│ NO  ─────│─── AC Live wire (to appliance)
│ NC       │    (unused)
└──────────┘
```

**COM** = Common (input)
**NO** = Normally Open (connected when relay is ON)
**NC** = Normally Closed (connected when relay is OFF)

### Buzzer and LED Wiring

```
Active Buzzer          ESP32
┌──────────┐          ┌──────┐
│ (+)      │──────────│ D25  │ (GPIO25)
│ (-)      │──────────│ GND  │
└──────────┘          └──────┘

Red LED                ESP32
    (+)───[220Ω]──────│ D27  │ (GPIO27)
    (-)───────────────│ GND  │

Green LED              ESP32
    (+)───[220Ω]──────│ D14  │ (GPIO14)
    (-)───────────────│ GND  │
```

---

## Common Mistakes & Troubleshooting

| Problem | Cause | Solution |
|---------|-------|----------|
| No OLED display | Wrong I2C address | Try `0x3D` instead of `0x3C` |
| Current always 0 | Wire not through ACS712 | Ensure load wire passes through IP+/IP- |
| Voltage reads 0 | ZMPT101B not connected to AC | Check AC mains connection (safely) |
| WiFi won't connect | Wrong credentials | Double-check SSID and password in code |
| ADC readings noisy | ADC2 used with WiFi | Use only ADC1 pins (GPIO32-39) |
| Buzzer always on | Pin floating HIGH | Add pull-down or initialize LOW in setup() |
| ESP32 resets randomly | Insufficient power | Use a good USB cable, or external 5V supply |

---

## Arduino IDE Setup

1. **Install ESP32 Board Support:**
   - Open Arduino IDE → File → Preferences
   - Add to Board Manager URLs:
     ```
     https://raw.githubusercontent.com/espressif/arduino-esp32/gh-pages/package_esp32_index.json
     ```
   - Tools → Board → Board Manager → Search "ESP32" → Install

2. **Install Required Libraries:**
   - Sketch → Include Library → Manage Libraries
   - Search and install:
     - `Adafruit SSD1306`
     - `Adafruit GFX Library`

3. **Select Board:**
   - Tools → Board → ESP32 Arduino → "ESP32 Dev Module"
   - Tools → Port → Select the correct COM port

4. **Upload:**
   - Update WiFi credentials and ThingSpeak API key in the code
   - Click Upload (→) button
