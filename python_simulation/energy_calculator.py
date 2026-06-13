# ============================================================================
# Smart Home Energy Monitoring System - Energy Calculator Module
# ============================================================================
# This module handles all energy-related calculations:
#   - Power (Watts) from voltage and current
#   - Energy consumption (kWh) over time
#   - Electricity cost estimation
#   - Daily and monthly consumption summaries
# ============================================================================

from python_simulation.config import ELECTRICITY_RATE, CURRENCY_SYMBOL


def calculate_power(voltage: float, current: float) -> float:
    """
    Calculate electrical power consumption.
    
    Formula: Power (W) = Voltage (V) × Current (A)
    
    Args:
        voltage: Measured voltage in Volts (V)
        current: Measured current in Amperes (A)
    
    Returns:
        Power consumption in Watts (W)
    
    Example:
        >>> calculate_power(230.0, 5.0)
        1150.0
    """
    power = voltage * current
    return round(power, 2)


def calculate_energy(power_watts: float, time_seconds: float) -> float:
    """
    Calculate energy consumed over a time period.
    
    Formula: Energy (kWh) = Power (W) × Time (hours) / 1000
    
    We divide by 1000 to convert Watt-hours to Kilowatt-hours.
    We divide time by 3600 to convert seconds to hours.
    
    Args:
        power_watts: Power consumption in Watts (W)
        time_seconds: Time duration in seconds
    
    Returns:
        Energy consumed in kilowatt-hours (kWh)
    
    Example:
        >>> calculate_energy(1000.0, 3600.0)  # 1000W for 1 hour
        1.0
    """
    time_hours = time_seconds / 3600.0  # Convert seconds to hours
    energy_kwh = (power_watts * time_hours) / 1000.0  # Convert Wh to kWh
    return round(energy_kwh, 6)


def calculate_cost(energy_kwh: float, rate: float = ELECTRICITY_RATE) -> float:
    """
    Calculate electricity cost for given energy consumption.
    
    Formula: Cost (₹) = Energy (kWh) × Rate (₹/kWh)
    
    Args:
        energy_kwh: Energy consumed in kilowatt-hours (kWh)
        rate: Cost per kWh (default: from config)
    
    Returns:
        Estimated cost in currency units
    
    Example:
        >>> calculate_cost(10.0, 8.0)  # 10 kWh at ₹8/kWh
        80.0
    """
    cost = energy_kwh * rate
    return round(cost, 2)


def calculate_current_from_power(power_watts: float, voltage: float) -> float:
    """
    Reverse-calculate current from known power and voltage.
    Useful for simulation when we know appliance wattage.
    
    Formula: Current (A) = Power (W) / Voltage (V)
    
    Args:
        power_watts: Power consumption in Watts
        voltage: Supply voltage in Volts
    
    Returns:
        Current in Amperes (A)
    
    Example:
        >>> calculate_current_from_power(1150.0, 230.0)
        5.0
    """
    if voltage == 0:
        return 0.0
    current = power_watts / voltage
    return round(current, 4)


def calculate_daily_consumption(readings: list) -> dict:
    """
    Calculate daily energy consumption summary from a list of readings.
    
    Args:
        readings: List of dicts, each containing:
                  {'power': float, 'energy': float, 'cost': float, ...}
    
    Returns:
        Dictionary with daily summary:
        {
            'total_energy_kwh': float,
            'total_cost': float,
            'avg_power': float,
            'peak_power': float,
            'num_readings': int
        }
    
    Example:
        >>> readings = [{'power': 500, 'energy': 0.001, 'cost': 0.008}]
        >>> summary = calculate_daily_consumption(readings)
    """
    if not readings:
        return {
            "total_energy_kwh": 0.0,
            "total_cost": 0.0,
            "avg_power": 0.0,
            "peak_power": 0.0,
            "num_readings": 0,
        }

    total_energy = sum(r.get("energy", 0) for r in readings)
    total_cost = sum(r.get("cost", 0) for r in readings)
    powers = [r.get("power", 0) for r in readings]
    avg_power = sum(powers) / len(powers)
    peak_power = max(powers)

    return {
        "total_energy_kwh": round(total_energy, 4),
        "total_cost": round(total_cost, 2),
        "avg_power": round(avg_power, 2),
        "peak_power": round(peak_power, 2),
        "num_readings": len(readings),
    }


def calculate_monthly_estimate(daily_energy_kwh: float) -> dict:
    """
    Estimate monthly consumption and cost based on daily average.
    
    Args:
        daily_energy_kwh: Average daily energy consumption in kWh
    
    Returns:
        Dictionary with monthly estimates:
        {
            'estimated_monthly_kwh': float,
            'estimated_monthly_cost': float,
            'daily_average_kwh': float
        }
    
    Example:
        >>> estimate = calculate_monthly_estimate(10.0)
        >>> print(f"Monthly: {estimate['estimated_monthly_kwh']} kWh")
        Monthly: 300.0 kWh
    """
    monthly_kwh = daily_energy_kwh * 30  # Approximate 30 days
    monthly_cost = calculate_cost(monthly_kwh)

    return {
        "estimated_monthly_kwh": round(monthly_kwh, 2),
        "estimated_monthly_cost": round(monthly_cost, 2),
        "daily_average_kwh": round(daily_energy_kwh, 4),
    }


def format_reading(voltage: float, current: float, power: float,
                   energy: float, cost: float) -> str:
    """
    Format a reading into a human-readable string for display.
    
    Args:
        voltage, current, power, energy, cost: Measurement values
    
    Returns:
        Formatted string
    """
    return (
        f"Voltage: {voltage:7.2f} V | "
        f"Current: {current:6.3f} A | "
        f"Power: {power:8.2f} W | "
        f"Energy: {energy:10.6f} kWh | "
        f"Cost: {CURRENCY_SYMBOL}{cost:.2f}"
    )


# ============================================================================
# Quick Test (Run this file directly to verify calculations)
# ============================================================================
if __name__ == "__main__":
    print("=" * 60)
    print("  Energy Calculator - Unit Tests")
    print("=" * 60)

    # Test 1: Power Calculation
    v, i = 230.0, 5.0
    p = calculate_power(v, i)
    print(f"\n[Test 1] Power = {v}V × {i}A = {p}W")
    assert p == 1150.0, f"Expected 1150.0, got {p}"

    # Test 2: Energy Calculation (1 hour)
    e = calculate_energy(1000.0, 3600.0)
    print(f"[Test 2] Energy = 1000W × 1hr = {e} kWh")
    assert e == 1.0, f"Expected 1.0, got {e}"

    # Test 3: Cost Calculation
    c = calculate_cost(10.0)
    print(f"[Test 3] Cost = 10 kWh x Rs.{ELECTRICITY_RATE} = Rs.{c}")
    assert c == 80.0, f"Expected 80.0, got {c}"

    # Test 4: Current from Power
    i2 = calculate_current_from_power(1150.0, 230.0)
    print(f"[Test 4] Current = 1150W / 230V = {i2}A")
    assert i2 == 5.0, f"Expected 5.0, got {i2}"

    # Test 5: Monthly Estimate
    monthly = calculate_monthly_estimate(10.0)
    print(f"[Test 5] Monthly: {monthly['estimated_monthly_kwh']} kWh, "
          f"Rs.{monthly['estimated_monthly_cost']}")

    print("\n✅ All tests passed!")
