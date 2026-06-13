# ============================================================================
# Smart Home Energy Monitoring System - Configuration
# ============================================================================
# This file contains all configurable parameters for the energy monitoring
# system. Adjust these values based on your region and requirements.
# ============================================================================

# --------------------------------------------------------------------------
# Electricity Rate Configuration
# --------------------------------------------------------------------------
# Cost per kilowatt-hour (kWh) in Indian Rupees (₹)
# Average domestic rate in India: ₹5-₹10 per kWh depending on state & slab
ELECTRICITY_RATE = 8.0  # ₹ per kWh

# Currency symbol for display
CURRENCY_SYMBOL = "₹"
CURRENCY_NAME = "INR"

# --------------------------------------------------------------------------
# Power Supply Configuration
# --------------------------------------------------------------------------
# Standard household voltage (India: 230V, US: 120V)
STANDARD_VOLTAGE = 230.0  # Volts

# Voltage fluctuation range (±)
VOLTAGE_FLUCTUATION = 10.0  # Volts (simulates real-world voltage variation)

# --------------------------------------------------------------------------
# Alert Thresholds
# --------------------------------------------------------------------------
# Power threshold for HIGH consumption alert (in Watts)
POWER_ALERT_THRESHOLD = 2000.0  # Watts

# Power threshold for CRITICAL / OVERLOAD alert (in Watts)
OVERLOAD_THRESHOLD = 3500.0  # Watts

# Daily energy consumption limit for alert (in kWh)
DAILY_ENERGY_LIMIT = 15.0  # kWh

# Monthly energy budget (in kWh)
MONTHLY_ENERGY_BUDGET = 300.0  # kWh

# --------------------------------------------------------------------------
# Appliance Definitions
# --------------------------------------------------------------------------
# Each appliance is defined with:
#   - name: Display name
#   - power: Typical power consumption in Watts
#   - category: Type of appliance
# --------------------------------------------------------------------------
APPLIANCES = [
    {"name": "LED Lights (5 bulbs)",   "power": 50,   "category": "Lighting"},
    {"name": "Ceiling Fan",            "power": 75,   "category": "Cooling"},
    {"name": "Television (LED 42\")",  "power": 100,  "category": "Entertainment"},
    {"name": "Refrigerator",           "power": 150,  "category": "Kitchen"},
    {"name": "Washing Machine",        "power": 500,  "category": "Laundry"},
    {"name": "Air Conditioner (1.5T)", "power": 1500, "category": "Cooling"},
    {"name": "Electric Iron",          "power": 1000, "category": "Utility"},
    {"name": "Microwave Oven",         "power": 1200, "category": "Kitchen"},
    {"name": "Water Heater (Geyser)",  "power": 2000, "category": "Utility"},
    {"name": "Desktop Computer",       "power": 300,  "category": "Office"},
]

# --------------------------------------------------------------------------
# Simulation Parameters
# --------------------------------------------------------------------------
# Time interval between sensor readings (in seconds)
READING_INTERVAL = 2  # seconds

# Number of readings before generating a report
READINGS_PER_REPORT = 50

# Noise factor for simulating real sensor variations (0.0 = no noise)
SENSOR_NOISE_FACTOR = 0.05  # 5% noise

# --------------------------------------------------------------------------
# Simulation Mode Descriptions
# --------------------------------------------------------------------------
SIMULATION_MODES = {
    "normal": {
        "name": "Normal Usage",
        "description": "Simulates typical household usage: lights, fan, TV, refrigerator",
        "appliances": ["LED Lights (5 bulbs)", "Ceiling Fan", "Television (LED 42\")", "Refrigerator"],
    },
    "high": {
        "name": "High Usage",
        "description": "Simulates high consumption: AC, iron, geyser running simultaneously",
        "appliances": ["LED Lights (5 bulbs)", "Air Conditioner (1.5T)", "Electric Iron", "Refrigerator"],
    },
    "multi": {
        "name": "Multi-Appliance",
        "description": "Simulates many appliances running at once",
        "appliances": ["LED Lights (5 bulbs)", "Ceiling Fan", "Television (LED 42\")",
                       "Refrigerator", "Washing Machine", "Desktop Computer"],
    },
    "overload": {
        "name": "Overload Condition",
        "description": "Simulates dangerous overload: all heavy appliances on",
        "appliances": ["Air Conditioner (1.5T)", "Water Heater (Geyser)", "Electric Iron",
                       "Microwave Oven", "Washing Machine"],
    },
}

# --------------------------------------------------------------------------
# ThingSpeak Cloud Configuration (Optional)
# --------------------------------------------------------------------------
# Sign up at https://thingspeak.com and create a channel with these fields:
#   Field 1: Voltage
#   Field 2: Current
#   Field 3: Power
#   Field 4: Energy (kWh)
#   Field 5: Cost (₹)
#   Field 6: Alert Status
# --------------------------------------------------------------------------
THINGSPEAK_ENABLED = False
THINGSPEAK_API_KEY = "YOUR_WRITE_API_KEY_HERE"
THINGSPEAK_CHANNEL_ID = "YOUR_CHANNEL_ID_HERE"
THINGSPEAK_BASE_URL = "https://api.thingspeak.com/update"

# --------------------------------------------------------------------------
# File Paths
# --------------------------------------------------------------------------
import os

# Get the project root directory (parent of python_simulation/)
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Data directory for CSV logs
DATA_DIR = os.path.join(PROJECT_ROOT, "data")

# Output directory for PDF reports
OUTPUT_DIR = os.path.join(PROJECT_ROOT, "outputs")

# Dashboard directory
DASHBOARD_DIR = os.path.join(PROJECT_ROOT, "dashboard")

# CSV log file path
CSV_LOG_FILE = os.path.join(DATA_DIR, "energy_log.csv")

# JSON file for real-time dashboard updates
JSON_REALTIME_FILE = os.path.join(DATA_DIR, "realtime_data.json")

# Ensure directories exist
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)
