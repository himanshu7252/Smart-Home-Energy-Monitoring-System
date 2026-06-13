# ============================================================================
# Smart Home Energy Monitoring System - Simulator Module
# ============================================================================
# This module simulates realistic energy sensor readings as if they were
# coming from physical sensors (ACS712 current sensor + ZMPT101B voltage
# sensor connected to an ESP32).
#
# Four simulation modes are available:
#   1. Normal Usage     - Typical household load
#   2. High Usage       - Heavy appliances running
#   3. Multi-Appliance  - Many devices simultaneously
#   4. Overload         - Dangerous overload condition
# ============================================================================

import csv
import json
import os
import random
import time
from datetime import datetime

from python_simulation.config import (
    APPLIANCES,
    CSV_LOG_FILE,
    JSON_REALTIME_FILE,
    READING_INTERVAL,
    SENSOR_NOISE_FACTOR,
    SIMULATION_MODES,
    STANDARD_VOLTAGE,
    VOLTAGE_FLUCTUATION,
    ELECTRICITY_RATE,
    CURRENCY_SYMBOL,
)
from python_simulation.energy_calculator import (
    calculate_cost,
    calculate_current_from_power,
    calculate_energy,
    calculate_power,
    calculate_daily_consumption,
    calculate_monthly_estimate,
)
from python_simulation.alert_engine import AlertEngine


class EnergySimulator:
    """
    Simulates a home energy monitoring system with realistic sensor data.
    
    This simulator generates voltage, current, power, energy, and cost
    readings that mimic what real sensors would produce. It adds realistic
    noise and fluctuations to make the data authentic.
    
    Usage:
        simulator = EnergySimulator(mode="normal")
        simulator.run(num_readings=50)
    """

    def __init__(self, mode: str = "normal"):
        """
        Initialize the simulator with a specific mode.
        
        Args:
            mode: One of 'normal', 'high', 'multi', 'overload'
        """
        # Validate mode
        if mode not in SIMULATION_MODES:
            print(f"⚠️  Unknown mode '{mode}'. Defaulting to 'normal'.")
            mode = "normal"

        self.mode = mode
        self.mode_config = SIMULATION_MODES[mode]

        # Get active appliances for this mode
        self.active_appliances = self._get_active_appliances()

        # Calculate total base power from active appliances
        self.base_power = sum(a["power"] for a in self.active_appliances)

        # Initialize alert engine
        self.alert_engine = AlertEngine()

        # Running totals
        self.total_energy_kwh = 0.0
        self.total_cost = 0.0
        self.readings = []
        self.reading_count = 0

        # Session start time
        self.session_start = datetime.now()

        # Initialize CSV log file with headers
        self._init_csv()

        print(f"\n{'='*60}")
        print(f"  🏠 Smart Home Energy Monitor - Simulator")
        print(f"{'='*60}")
        print(f"  Mode         : {self.mode_config['name']}")
        print(f"  Description  : {self.mode_config['description']}")
        print(f"  Appliances   : {len(self.active_appliances)}")
        print(f"  Base Power   : {self.base_power}W")
        print(f"  Rate         : {CURRENCY_SYMBOL}{ELECTRICITY_RATE}/kWh")
        print(f"{'='*60}")
        print(f"\n  Active Appliances:")
        for app in self.active_appliances:
            print(f"    ⚡ {app['name']:30s} → {app['power']:>6}W")
        print()

    def _get_active_appliances(self) -> list:
        """Get the list of active appliance objects for the current mode."""
        active_names = self.mode_config["appliances"]
        active = []
        for name in active_names:
            for app in APPLIANCES:
                if app["name"] == name:
                    active.append(app.copy())
                    break
        return active

    def _init_csv(self):
        """Initialize the CSV log file with column headers."""
        # Create header row if file doesn't exist or is empty
        write_header = not os.path.exists(CSV_LOG_FILE) or os.path.getsize(CSV_LOG_FILE) == 0

        if write_header:
            with open(CSV_LOG_FILE, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow([
                    "Timestamp", "Voltage (V)", "Current (A)", "Power (W)",
                    "Energy (kWh)", "Cumulative Energy (kWh)",
                    "Cost (₹)", "Cumulative Cost (₹)",
                    "Alert Status", "Active Appliances", "Mode"
                ])

    def _add_noise(self, value: float, noise_factor: float = SENSOR_NOISE_FACTOR) -> float:
        """
        Add realistic sensor noise to a reading.
        
        Real sensors have small random fluctuations. This simulates
        that by adding ±noise_factor% variation.
        
        Args:
            value: The base value
            noise_factor: Maximum percentage variation (0.05 = 5%)
        
        Returns:
            Value with random noise added
        """
        noise = value * random.uniform(-noise_factor, noise_factor)
        return value + noise

    def simulate_voltage(self) -> float:
        """
        Simulate voltage reading from ZMPT101B voltage sensor.
        
        In India, standard voltage is 230V ± 10V.
        We add small random fluctuations to mimic real readings.
        
        Returns:
            Simulated voltage in Volts
        """
        # Base voltage with standard fluctuation
        voltage = STANDARD_VOLTAGE + random.uniform(
            -VOLTAGE_FLUCTUATION, VOLTAGE_FLUCTUATION
        )
        # Add sensor noise
        voltage = self._add_noise(voltage)
        return round(voltage, 2)

    def simulate_current(self, voltage: float) -> float:
        """
        Simulate current reading from ACS712 current sensor.
        
        Current is calculated based on active appliance power and
        the measured voltage, with realistic noise added.
        
        Args:
            voltage: Current voltage reading
        
        Returns:
            Simulated current in Amperes
        """
        # Calculate theoretical current from total appliance power
        # Add some variation (appliances don't draw constant power)
        power_variation = self.base_power * random.uniform(0.90, 1.10)
        current = calculate_current_from_power(power_variation, voltage)

        # Add sensor noise
        current = self._add_noise(current)
        return round(max(0.0, current), 4)  # Current can't be negative

    def take_reading(self) -> dict:
        """
        Take a single simulated sensor reading.
        
        This method:
        1. Simulates voltage and current sensor values
        2. Calculates power, energy, and cost
        3. Checks alert thresholds
        4. Logs data to CSV
        5. Updates real-time JSON file for dashboard
        
        Returns:
            Dictionary with all reading data
        """
        self.reading_count += 1
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # Step 1: Simulate sensor readings
        voltage = self.simulate_voltage()
        current = self.simulate_current(voltage)

        # Step 2: Calculate power
        power = calculate_power(voltage, current)

        # Step 3: Calculate energy consumed since last reading
        energy = calculate_energy(power, READING_INTERVAL)

        # Step 4: Update cumulative totals
        self.total_energy_kwh += energy
        cost = calculate_cost(energy)
        self.total_cost += cost

        # Step 5: Check alerts
        alert = self.alert_engine.check(
            power=power,
            daily_energy=self.total_energy_kwh
        )

        # Build reading dictionary
        reading = {
            "reading_id": self.reading_count,
            "timestamp": timestamp,
            "voltage": voltage,
            "current": current,
            "power": power,
            "energy": energy,
            "cumulative_energy": round(self.total_energy_kwh, 6),
            "cost": cost,
            "cumulative_cost": round(self.total_cost, 2),
            "alert_status": alert["severity"],
            "alert_message": alert["message"],
            "active_appliances": [a["name"] for a in self.active_appliances],
            "mode": self.mode_config["name"],
        }

        # Store in memory
        self.readings.append(reading)

        # Step 6: Log to CSV
        self._log_to_csv(reading)

        # Step 7: Update real-time JSON for dashboard
        self._update_realtime_json(reading)

        return reading

    def _log_to_csv(self, reading: dict):
        """Append a reading to the CSV log file."""
        with open(CSV_LOG_FILE, "a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow([
                reading["timestamp"],
                reading["voltage"],
                reading["current"],
                reading["power"],
                reading["energy"],
                reading["cumulative_energy"],
                reading["cost"],
                reading["cumulative_cost"],
                reading["alert_status"],
                "; ".join(reading["active_appliances"]),
                reading["mode"],
            ])

    def _update_realtime_json(self, reading: dict):
        """
        Write the latest reading to a JSON file for the web dashboard.
        The dashboard polls this file to show real-time data.
        """
        # Build dashboard-friendly data structure
        daily_summary = calculate_daily_consumption(self.readings)
        monthly_est = calculate_monthly_estimate(
            daily_summary["total_energy_kwh"] if daily_summary["total_energy_kwh"] > 0 else 0.0
        )

        # Get recent history for charts (last 30 readings)
        recent = self.readings[-30:]

        dashboard_data = {
            "current_reading": {
                "timestamp": reading["timestamp"],
                "voltage": reading["voltage"],
                "current": reading["current"],
                "power": reading["power"],
                "energy": reading["energy"],
                "cumulative_energy": reading["cumulative_energy"],
                "cost": reading["cost"],
                "cumulative_cost": reading["cumulative_cost"],
            },
            "alert": {
                "severity": reading["alert_status"],
                "message": reading["alert_message"],
            },
            "daily_summary": daily_summary,
            "monthly_estimate": monthly_est,
            "active_appliances": [
                {"name": a["name"], "power": a["power"], "category": a["category"]}
                for a in self.active_appliances
            ],
            "mode": reading["mode"],
            "session_start": self.session_start.strftime("%Y-%m-%d %H:%M:%S"),
            "total_readings": self.reading_count,
            "history": {
                "timestamps": [r["timestamp"] for r in recent],
                "voltages": [r["voltage"] for r in recent],
                "currents": [r["current"] for r in recent],
                "powers": [r["power"] for r in recent],
                "energies": [r["cumulative_energy"] for r in recent],
                "costs": [r["cumulative_cost"] for r in recent],
            },
            "alert_summary": self.alert_engine.get_alert_summary(),
        }

        # Write to JSON file (dashboard reads this)
        with open(JSON_REALTIME_FILE, "w", encoding="utf-8") as f:
            json.dump(dashboard_data, f, indent=2)

    def print_reading(self, reading: dict):
        """Pretty-print a reading to the console."""
        # Color-code the alert status
        alert_colors = {
            "NORMAL": "✅",
            "WARNING": "🟡",
            "CRITICAL": "🔴",
            "ENERGY_LIMIT": "🟠",
        }
        icon = alert_colors.get(reading["alert_status"], "❓")

        print(
            f"  [{reading['reading_id']:>4}] "
            f"{reading['timestamp']} | "
            f"V: {reading['voltage']:>7.2f}V | "
            f"I: {reading['current']:>6.3f}A | "
            f"P: {reading['power']:>8.2f}W | "
            f"E: {reading['cumulative_energy']:>10.6f} kWh | "
            f"Cost: {CURRENCY_SYMBOL}{reading['cumulative_cost']:>8.2f} | "
            f"{icon} {reading['alert_status']}"
        )

    def run(self, num_readings: int = 50, print_output: bool = True) -> list:
        """
        Run the simulation for a specified number of readings.
        
        Args:
            num_readings: Number of readings to simulate
            print_output: Whether to print readings to console
        
        Returns:
            List of all reading dictionaries
        """
        print(f"\n  📊 Starting simulation: {num_readings} readings "
              f"(interval: {READING_INTERVAL}s)")
        print(f"  {'─' * 110}")

        try:
            for i in range(num_readings):
                reading = self.take_reading()

                if print_output:
                    self.print_reading(reading)

                # Print alert message if not normal
                if reading["alert_status"] != "NORMAL" and print_output:
                    print(f"        ↳ {reading['alert_message']}")

                # Wait before next reading (simulates real-time sensor polling)
                if i < num_readings - 1:
                    time.sleep(READING_INTERVAL)

        except KeyboardInterrupt:
            print(f"\n\n  ⏹  Simulation stopped by user after {self.reading_count} readings.")

        # Print session summary
        self._print_summary()

        return self.readings

    def _print_summary(self):
        """Print a summary of the simulation session."""
        summary = calculate_daily_consumption(self.readings)
        alert_summary = self.alert_engine.get_alert_summary()

        print(f"\n  {'='*60}")
        print(f"  📋 Session Summary")
        print(f"  {'='*60}")
        print(f"  Total Readings     : {self.reading_count}")
        print(f"  Total Energy       : {self.total_energy_kwh:.6f} kWh")
        print(f"  Total Cost         : {CURRENCY_SYMBOL}{self.total_cost:.2f}")
        print(f"  Average Power      : {summary['avg_power']:.2f} W")
        print(f"  Peak Power         : {summary['peak_power']:.2f} W")
        print(f"  {'─'*60}")
        print(f"  Alerts Generated   : {alert_summary['total_alerts']}")
        print(f"    Critical         : {alert_summary.get('CRITICAL', 0)}")
        print(f"    Warning          : {alert_summary.get('WARNING', 0)}")
        print(f"    Energy Limit     : {alert_summary.get('ENERGY_LIMIT', 0)}")
        print(f"  {'─'*60}")
        print(f"  CSV Log            : {CSV_LOG_FILE}")
        print(f"  Real-time JSON     : {JSON_REALTIME_FILE}")
        print(f"  {'='*60}")

    def get_readings(self) -> list:
        """Return all collected readings."""
        return self.readings


# ============================================================================
# Standalone execution for testing
# ============================================================================
if __name__ == "__main__":
    import sys

    mode = sys.argv[1] if len(sys.argv) > 1 else "normal"
    count = int(sys.argv[2]) if len(sys.argv) > 2 else 10

    print(f"\n  Running simulator in '{mode}' mode for {count} readings...")
    sim = EnergySimulator(mode=mode)
    sim.run(num_readings=count)
