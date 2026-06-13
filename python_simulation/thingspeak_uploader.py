# ============================================================================
# Smart Home Energy Monitoring System - ThingSpeak Cloud Uploader
# ============================================================================
# This module provides optional cloud integration with ThingSpeak IoT
# platform. It uploads energy readings to a ThingSpeak channel where
# they can be visualized on the ThingSpeak dashboard.
#
# Setup Instructions:
#   1. Create a free account at https://thingspeak.com
#   2. Create a new Channel with 6 fields:
#      - Field 1: Voltage (V)
#      - Field 2: Current (A)
#      - Field 3: Power (W)
#      - Field 4: Energy (kWh)
#      - Field 5: Cost (₹)
#      - Field 6: Alert Status (0=Normal, 1=Warning, 2=Critical)
#   3. Copy the Write API Key
#   4. Update THINGSPEAK_API_KEY in config.py
#   5. Set THINGSPEAK_ENABLED = True in config.py
# ============================================================================

import time

from python_simulation.config import (
    THINGSPEAK_API_KEY,
    THINGSPEAK_BASE_URL,
    THINGSPEAK_ENABLED,
)

# Alert severity to numeric mapping (for ThingSpeak field)
ALERT_NUMERIC = {
    "NORMAL": 0,
    "WARNING": 1,
    "CRITICAL": 2,
    "ENERGY_LIMIT": 3,
}


def upload_reading(voltage: float, current: float, power: float,
                   energy: float, cost: float,
                   alert_status: str = "NORMAL") -> bool:
    """
    Upload a single reading to ThingSpeak cloud platform.
    
    ThingSpeak has a rate limit of 1 update per 15 seconds on free tier.
    This function handles the rate limiting gracefully.
    
    Args:
        voltage: Voltage reading in Volts
        current: Current reading in Amperes
        power: Power reading in Watts
        energy: Cumulative energy in kWh
        cost: Cumulative cost
        alert_status: Alert severity string
    
    Returns:
        True if upload was successful, False otherwise
    """
    # Check if ThingSpeak is enabled
    if not THINGSPEAK_ENABLED:
        return False

    if THINGSPEAK_API_KEY == "YOUR_WRITE_API_KEY_HERE":
        print("  ⚠️  ThingSpeak API key not configured. Skipping cloud upload.")
        print("  ℹ️  To enable: Update THINGSPEAK_API_KEY in config.py")
        return False

    try:
        import requests
    except ImportError:
        print("  ⚠️  'requests' library not installed. Install with: pip install requests")
        return False

    # Build the payload
    alert_num = ALERT_NUMERIC.get(alert_status, 0)

    payload = {
        "api_key": THINGSPEAK_API_KEY,
        "field1": round(voltage, 2),
        "field2": round(current, 4),
        "field3": round(power, 2),
        "field4": round(energy, 6),
        "field5": round(cost, 2),
        "field6": alert_num,
    }

    try:
        response = requests.post(THINGSPEAK_BASE_URL, data=payload, timeout=10)

        if response.status_code == 200 and response.text != "0":
            return True
        else:
            print(f"  ⚠️  ThingSpeak upload failed. Response: {response.text}")
            return False

    except requests.exceptions.ConnectionError:
        print("  ⚠️  No internet connection. Skipping ThingSpeak upload.")
        return False
    except requests.exceptions.Timeout:
        print("  ⚠️  ThingSpeak request timed out.")
        return False
    except Exception as e:
        print(f"  ⚠️  ThingSpeak upload error: {e}")
        return False


def upload_batch(readings: list, delay: float = 16.0) -> dict:
    """
    Upload a batch of readings to ThingSpeak with rate limiting.
    
    Note: Free ThingSpeak tier allows 1 update per 15 seconds.
    This function adds a 16-second delay between uploads.
    
    Args:
        readings: List of reading dictionaries
        delay: Seconds between uploads (min 15 for free tier)
    
    Returns:
        Dictionary with upload statistics
    """
    if not THINGSPEAK_ENABLED:
        print("  ℹ️  ThingSpeak is disabled. Enable in config.py")
        return {"uploaded": 0, "failed": 0, "total": len(readings)}

    success = 0
    failed = 0

    print(f"  ☁️  Uploading {len(readings)} readings to ThingSpeak...")
    print(f"  ⏱  Estimated time: {len(readings) * delay / 60:.1f} minutes "
          f"(rate limit: 1 per {delay}s)")

    for i, r in enumerate(readings):
        result = upload_reading(
            voltage=r.get("voltage", 0),
            current=r.get("current", 0),
            power=r.get("power", 0),
            energy=r.get("cumulative_energy", 0),
            cost=r.get("cumulative_cost", 0),
            alert_status=r.get("alert_status", "NORMAL"),
        )

        if result:
            success += 1
            print(f"    ✅ [{i+1}/{len(readings)}] Uploaded successfully")
        else:
            failed += 1
            print(f"    ❌ [{i+1}/{len(readings)}] Upload failed")

        # Rate limit delay (skip for last reading)
        if i < len(readings) - 1:
            time.sleep(delay)

    stats = {"uploaded": success, "failed": failed, "total": len(readings)}
    print(f"\n  ☁️  Upload complete: {success}/{len(readings)} successful")
    return stats


# ============================================================================
# Standalone test
# ============================================================================
if __name__ == "__main__":
    print("\n  ☁️  ThingSpeak Uploader Test")
    print(f"  Enabled: {THINGSPEAK_ENABLED}")
    print(f"  API Key: {'Configured' if THINGSPEAK_API_KEY != 'YOUR_WRITE_API_KEY_HERE' else 'Not configured'}")

    # Test upload
    result = upload_reading(
        voltage=230.5, current=4.35, power=1002.67,
        energy=0.5, cost=4.0, alert_status="NORMAL"
    )
    print(f"  Upload result: {'Success' if result else 'Skipped/Failed'}")
