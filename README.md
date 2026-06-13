# ⚡ Smart Home Energy Monitoring System

<div align="center">

![Python](https://img.shields.io/badge/Python-3.8+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Arduino](https://img.shields.io/badge/Arduino-ESP32-00979D?style=for-the-badge&logo=arduino&logoColor=white)
![IoT](https://img.shields.io/badge/IoT-Smart_Home-FF6F00?style=for-the-badge&logo=homeassistant&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)

**A real-time IoT system that monitors home electricity consumption, calculates costs, generates alerts, and displays data on a beautiful web dashboard.**

[Features](#-features) •
[Architecture](#-architecture) •
[Setup](#-setup--installation) •
[Dashboard](#-dashboard) •
[Documentation](#-documentation)

</div>

---

## 📋 Overview

The **Smart Home Energy Monitoring System** is an IoT project that measures voltage and current flowing through home appliances, calculates power consumption and electricity cost in real-time, and sends alerts when usage exceeds safe thresholds.

This project includes **both hardware and virtual simulation** implementations — making it fully functional without physical components.

### Problem Statement

- 🏠 Homeowners waste **10-30% electricity** unknowingly (standby loads, inefficient appliances)
- 💡 No visibility into **which appliances consume the most** energy
- 💸 Surprise **high electricity bills** due to lack of monitoring
- ⚠️ No automated **alerts for abnormal or dangerous consumption**

### Solution

This system provides:
- **Real-time monitoring** of voltage, current, and power
- **Energy consumption tracking** (hourly, daily, monthly)
- **Cost estimation** based on configurable electricity rates
- **Smart alerts** for high consumption and overload conditions
- **Beautiful dashboard** with gauges, charts, and appliance tracking
- **PDF/CSV reports** for energy usage analysis

---

## ✨ Features

| Feature | Description |
|---------|-------------|
| ⚡ Real-Time Monitoring | Live voltage, current, and power readings every 2 seconds |
| 📊 Web Dashboard | Premium dark-themed dashboard with gauges, charts, and alerts |
| 🔔 Smart Alerts | Warning and Critical alerts for overconsumption and overload |
| 💰 Cost Estimation | Real-time electricity cost calculation (₹/kWh configurable) |
| 📅 Monthly Projections | Estimates monthly bill based on current usage patterns |
| 🏠 Appliance Tracking | Shows which appliances are active and their individual power |
| 📄 PDF Reports | Professional energy consumption reports in PDF format |
| 📝 CSV Logging | Continuous data logging for historical analysis |
| ☁️ Cloud Integration | Optional ThingSpeak cloud upload for remote monitoring |
| 🎮 4 Simulation Modes | Normal, High Usage, Multi-Appliance, and Overload scenarios |
| 🔧 ESP32 Hardware Code | Complete Arduino sketch for real hardware implementation |

---

## 🏗 Architecture

```
┌─────────────────────────────────────────────────────┐
│                    INPUT LAYER                       │
│  ┌──────────┐  ┌──────────┐  ┌────────────────┐    │
│  │ Voltage  │  │ Current  │  │ Appliance      │    │
│  │ Sensor   │  │ Sensor   │  │ Status (Relay) │    │
│  └────┬─────┘  └────┬─────┘  └──────┬─────────┘    │
│       └──────────┬───┘               │              │
│              ┌───▼───┐               │              │
│              │ ESP32 │◄──────────────┘              │
│              └───┬───┘                              │
└──────────────────┼──────────────────────────────────┘
                   │
┌──────────────────┼──────────────────────────────────┐
│             PROCESSING LAYER                         │
│  ┌───────────────▼────────────────┐                  │
│  │  Power = Voltage × Current    │                  │
│  │  Energy = Power × Time (kWh)  │                  │
│  │  Cost = Energy × Rate (₹/kWh) │                  │
│  │  Alert = Power > Threshold?   │                  │
│  └───────────────┬────────────────┘                  │
└──────────────────┼──────────────────────────────────┘
                   │
┌──────────────────┼──────────────────────────────────┐
│              OUTPUT LAYER                            │
│  ┌──────────┐ ┌──────────┐ ┌───────┐ ┌──────────┐  │
│  │Dashboard │ │CSV/PDF   │ │Alerts │ │ThingSpeak│  │
│  │(Web UI)  │ │Reports   │ │(Buzz) │ │(Cloud)   │  │
│  └──────────┘ └──────────┘ └───────┘ └──────────┘  │
└─────────────────────────────────────────────────────┘
```

### Workflow

```
Current Sensor → ESP32 → Energy Calculation → Cloud Dashboard → Alert Engine → Energy Report
```

---

## 🔧 Hardware Components

| Component | Model | Purpose |
|-----------|-------|---------|
| Microcontroller | ESP32-WROOM-32 | Main controller with Wi-Fi |
| Current Sensor | ACS712 (30A) | Measures AC current through load |
| Voltage Sensor | ZMPT101B | Measures AC voltage (stepped down) |
| Relay Module | 5V Single-Channel | Switches appliances ON/OFF |
| Display | 0.96" OLED SSD1306 | Shows readings locally |
| Buzzer | Active Buzzer | Audible alert on overload |
| LED (Red) | 5mm Red + 220Ω | Visual alert indicator |
| LED (Green) | 5mm Green + 220Ω | Normal status indicator |

> **Note:** Hardware is **optional**. The Python simulation provides identical functionality without physical components.

---

## 🛠 Tech Stack

| Layer | Technology |
|-------|-----------|
| Microcontroller | ESP32 / Python Simulation |
| Sensors | ACS712 + ZMPT101B |
| Dashboard | HTML5 + CSS3 + JavaScript |
| Charts | Chart.js |
| Backend | Python 3.8+ |
| Reports | fpdf2 (PDF) + CSV |
| Cloud | ThingSpeak (Optional) |

---

## 📁 Folder Structure

```
Smart-Home-Energy-Monitoring-System/
│
├── arduino_code/                # ESP32 hardware code
│   └── energy_monitor/
│       └── energy_monitor.ino   # Arduino sketch
│
├── python_simulation/           # Python virtual simulation
│   ├── __init__.py
│   ├── config.py                # Configuration & constants
│   ├── energy_calculator.py     # Power/energy/cost formulas
│   ├── alert_engine.py          # Threshold-based alerting
│   ├── simulator.py             # Sensor data simulation
│   ├── report_generator.py      # CSV & PDF report generation
│   └── thingspeak_uploader.py   # Cloud integration (optional)
│
├── dashboard/                   # Web-based monitoring dashboard
│   ├── index.html               # Dashboard layout
│   ├── styles.css               # Dark theme styling
│   └── app.js                   # Charts & real-time updates
│
├── data/                        # Generated CSV/JSON data
├── outputs/                     # Generated PDF reports
├── images/                      # Screenshots for documentation
├── circuit_diagram/             # Circuit wiring diagrams
├── reports/                     # Sample reports
├── docs/                        # Additional documentation
│
├── main.py                      # 🚀 Main entry point
├── requirements.txt             # Python dependencies
├── .gitignore                   # Git ignore rules
└── README.md                    # This file
```

---

## 🚀 Setup & Installation

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- Web browser (Chrome, Firefox, Edge)

### Step 1: Clone the Repository

```bash
git clone https://github.com/yourusername/Smart-Home-Energy-Monitoring-System.git
cd Smart-Home-Energy-Monitoring-System
```

### Step 2: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 3: Run the Project

```bash
python main.py
```

This opens an **interactive menu** where you can select a simulation mode. The dashboard automatically opens in your browser.

### Command-Line Options

```bash
# Run specific mode directly
python main.py --mode normal
python main.py --mode high
python main.py --mode multi
python main.py --mode overload

# Custom number of readings
python main.py --mode normal --readings 200

# Generate report from existing data
python main.py --report

# Run without dashboard
python main.py --mode normal --no-dashboard
```

---

## 📊 Dashboard

The web dashboard provides real-time monitoring with:

- **4 Gauge Widgets** — Voltage, Current, Power, Energy
- **4 Summary Cards** — Total Cost, Monthly Estimate, Peak Power, Total Readings
- **Power Chart** — Real-time power consumption with voltage overlay
- **Energy Chart** — Cumulative energy consumption with cost tracking
- **Appliance List** — Active appliances with individual power ratings
- **Alert Log** — History of warning and critical alerts

The dashboard uses a **premium dark glassmorphism theme** with smooth animations and is fully responsive.

---

## 🎮 Simulation Modes

| Mode | Description | Typical Power |
|------|-------------|---------------|
| 🟢 Normal | Lights, fan, TV, fridge | ~375W |
| 🟡 High Usage | AC, iron, geyser + lights | ~2700W |
| 🔵 Multi-Appliance | 6 devices simultaneously | ~1175W |
| 🔴 Overload | All heavy appliances on | ~6200W |

---

## 📄 Sample Output

### Console Output
```
  [  1] 2025-01-15 10:30:00 | V:  228.45V | I:  1.623A | P:   370.75W | E: 0.000206 kWh | Cost: ₹    0.00 | ✅ NORMAL
  [  2] 2025-01-15 10:30:02 | V:  231.20V | I:  1.658A | P:   383.15W | E: 0.000419 kWh | Cost: ₹    0.00 | ✅ NORMAL
```

### Alert Examples
```
  🟡 HIGH CONSUMPTION! Power: 2500W (Threshold: 2000W). Consider turning off non-essential appliances.
  🔴 CRITICAL OVERLOAD! Power: 4200W (Limit: 3500W). Risk of circuit damage!
```

---

## 🔌 Circuit Diagram

### ESP32 Pin Connections

| Component | Pin | ESP32 GPIO |
|-----------|-----|------------|
| ACS712 OUT | Analog | GPIO36 (VP) |
| ZMPT101B OUT | Analog | GPIO39 (VN) |
| OLED SDA | I2C | GPIO21 |
| OLED SCL | I2C | GPIO22 |
| Relay IN | Digital | GPIO26 |
| Buzzer | Digital | GPIO25 |
| Red LED | Digital | GPIO27 |
| Green LED | Digital | GPIO14 |

> See `docs/hardware_guide.md` for detailed wiring instructions.

---

## 📚 Documentation

- [Project Explanation](docs/project_explanation.md) — Detailed project overview
- [Hardware Guide](docs/hardware_guide.md) — Component wiring & setup
- [Simulation Guide](docs/simulation_guide.md) — Running virtual simulations
- [Interview Preparation](docs/interview_prep.md) — 10 Q&A for interviews

---

## 🚀 Future Improvements

- [ ] **Machine Learning** — Predict future consumption patterns
- [ ] **Mobile App** — Flutter/React Native companion app
- [ ] **Multi-Room Monitoring** — Individual room energy tracking
- [ ] **Solar Integration** — Track solar generation vs. consumption
- [ ] **Voice Control** — Alexa/Google Assistant integration
- [ ] **Database Backend** — Replace CSV with SQLite/PostgreSQL
- [ ] **MQTT Protocol** — Replace HTTP polling with MQTT pub/sub
- [ ] **OTA Updates** — Over-the-air firmware updates for ESP32
- [ ] **Appliance Detection** — AI-based appliance identification from power signatures

---

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

## 📄 License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.

---

## ⭐ Star This Repository

If this project helped you, please consider giving it a ⭐ on GitHub!

---

<div align="center">

**Built with ❤️ for Smart Energy Management**

*IoT Course Project — Smart Home Energy Monitoring System*

</div>
