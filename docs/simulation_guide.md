# 🎮 Simulation Guide — Smart Home Energy Monitoring System

## Overview

The **Python simulation** lets you run the complete energy monitoring system **without any hardware**. It generates realistic sensor data (voltage, current) with noise, calculates energy and cost, triggers alerts, logs data to CSV, and serves a real-time web dashboard.

---

## Prerequisites

- **Python 3.8+** installed
- Dependencies installed: `pip install -r requirements.txt`

---

## Quick Start

```bash
# Navigate to project directory
cd Smart-Home-Energy-Monitoring-System

# Run the interactive menu
python main.py
```

Select a mode from the menu and press Enter. The dashboard will automatically open in your browser.

---

## Simulation Modes Explained

### 🟢 Mode 1: Normal Usage

**What it simulates:** A typical household during the day with basic appliances running.

| Appliance | Power |
|-----------|-------|
| LED Lights (5 bulbs) | 50W |
| Ceiling Fan | 75W |
| Television (LED 42") | 100W |
| Refrigerator | 150W |
| **Total** | **~375W** |

**Expected behavior:**
- Power stays consistently around 350-400W
- Alert status remains ✅ NORMAL
- Cost accumulates slowly
- Voltage fluctuates around 220-240V (realistic)

**When to use:** To demonstrate the system working under normal, safe conditions.

---

### 🟡 Mode 2: High Usage

**What it simulates:** A household running heavy appliances — air conditioner, electric iron, etc.

| Appliance | Power |
|-----------|-------|
| LED Lights (5 bulbs) | 50W |
| Air Conditioner (1.5T) | 1500W |
| Electric Iron | 1000W |
| Refrigerator | 150W |
| **Total** | **~2700W** |

**Expected behavior:**
- Power stays above **2000W warning threshold**
- Alert status shows 🟡 WARNING
- Dashboard alert banner activates
- Buzzer would beep once (on hardware)
- Cost accumulates rapidly

**When to use:** To demonstrate the warning alert system.

---

### 🔵 Mode 3: Multi-Appliance

**What it simulates:** Many devices running simultaneously — common in evenings.

| Appliance | Power |
|-----------|-------|
| LED Lights (5 bulbs) | 50W |
| Ceiling Fan | 75W |
| Television (LED 42") | 100W |
| Refrigerator | 150W |
| Washing Machine | 500W |
| Desktop Computer | 300W |
| **Total** | **~1175W** |

**Expected behavior:**
- Power around 1100-1250W (moderate-high)
- Alert status stays ✅ NORMAL (below 2000W threshold)
- Good for showing multiple appliances on dashboard
- Moderate cost accumulation

**When to use:** To showcase the appliance tracking feature.

---

### 🔴 Mode 4: Overload Condition

**What it simulates:** A dangerous scenario where all heavy appliances are turned on simultaneously.

| Appliance | Power |
|-----------|-------|
| Air Conditioner (1.5T) | 1500W |
| Water Heater (Geyser) | 2000W |
| Electric Iron | 1000W |
| Microwave Oven | 1200W |
| Washing Machine | 500W |
| **Total** | **~6200W** |

**Expected behavior:**
- Power exceeds **3500W critical threshold**
- Alert status shows 🔴 CRITICAL
- Dashboard shows red alert banner with pulsing animation
- Buzzer would give 3 rapid beeps (on hardware)
- Red LED ON, Green LED OFF (on hardware)
- Very rapid cost accumulation

**When to use:** To demonstrate the critical/overload alert system. **Best for screenshots!**

---

## Command-Line Usage

```bash
# Run specific mode directly (skip interactive menu)
python main.py --mode normal
python main.py --mode high
python main.py --mode multi
python main.py --mode overload

# Specify number of readings
python main.py --mode normal --readings 200   # Run for 200 readings

# Use different port for dashboard
python main.py --mode normal --port 9000

# Run without dashboard (console only)
python main.py --mode normal --no-dashboard

# Generate report from existing data
python main.py --report
```

---

## What Happens When You Run

1. **CSV data is cleared** from previous run
2. **Dashboard server starts** on http://localhost:8000
3. **Browser opens** automatically to the dashboard
4. **Simulation begins** — readings appear in terminal every 2 seconds
5. **Dashboard updates** in real-time via JSON polling
6. After all readings complete:
   - **PDF report** is generated in `outputs/` folder
   - **CSV summary** is saved in `outputs/` folder
7. Dashboard remains running until you press `Ctrl+C`

---

## Dashboard Features

### What You'll See

1. **4 Gauge Widgets** (top row)
   - Voltage: ~220-240V (animated ring)
   - Current: varies by mode (animated ring)
   - Power: varies by mode (ring color changes with alert level)
   - Energy: cumulative kWh (animated ring)

2. **4 Summary Cards** (second row)
   - 💰 Total Cost — accumulated electricity cost
   - 📅 Monthly Estimate — projected monthly bill
   - 📈 Peak Power — highest power reading in session
   - 📊 Total Readings — count of readings taken

3. **Power Chart** (wide chart)
   - Yellow line: Power (W) over time
   - Blue line: Voltage (V) on secondary axis
   - Shows last 30 readings

4. **Energy Chart** (narrow chart)
   - Green bars: Cumulative Energy (kWh)
   - Pink line: Cumulative Cost (₹)

5. **Active Appliances** (bottom left)
   - List of all active appliances with category icons
   - Individual power rating for each
   - Green pulsing dot = active

6. **Alert Log** (bottom right)
   - Counter: Critical / Warning / Normal counts
   - Log entries with timestamps

---

## Generated Files

After running a simulation, you'll find:

| File | Location | Description |
|------|----------|-------------|
| `energy_log.csv` | `data/` | Complete CSV log of all readings |
| `realtime_data.json` | `data/` | Real-time JSON (dashboard reads this) |
| `energy_report_*.pdf` | `outputs/` | Professional PDF report |
| `energy_summary_*.csv` | `outputs/` | Summary CSV with statistics |

---

## Customizing the Simulation

### Change Electricity Rate

Edit `python_simulation/config.py`:
```python
ELECTRICITY_RATE = 8.0  # Change to your local rate (₹/kWh)
```

### Change Alert Thresholds

```python
POWER_ALERT_THRESHOLD = 2000.0   # Warning threshold (Watts)
OVERLOAD_THRESHOLD = 3500.0      # Critical threshold (Watts)
DAILY_ENERGY_LIMIT = 15.0        # Daily limit (kWh)
```

### Add Custom Appliances

```python
APPLIANCES = [
    {"name": "My Custom Appliance", "power": 800, "category": "Custom"},
    # ... add more
]
```

### Change Simulation Speed

```python
READING_INTERVAL = 2  # Change to 1 for faster, 5 for slower
```

---

## Taking Screenshots for GitHub

Run each mode and capture:

1. **Terminal output** — Select "Normal" mode, let ~10 readings print
2. **Dashboard gauges** — Screenshot the top gauge section
3. **Dashboard charts** — After ~15 readings, charts will have good data
4. **Alert banner** — Run "Overload" mode, capture red alert banner
5. **PDF report** — Open the generated PDF from `outputs/` folder
6. **CSV data** — Open `data/energy_log.csv` in Excel or text editor
