# ============================================================================
# Smart Home Energy Monitoring System - Alert Engine Module
# ============================================================================
# This module handles threshold-based alert generation:
#   - High power consumption alerts
#   - Overload / critical alerts
#   - Daily energy limit alerts
#   - Alert history tracking
# ============================================================================

import time
from datetime import datetime

from python_simulation.config import (
    POWER_ALERT_THRESHOLD,
    OVERLOAD_THRESHOLD,
    DAILY_ENERGY_LIMIT,
    CURRENCY_SYMBOL,
)


# --------------------------------------------------------------------------
# Alert Severity Levels
# --------------------------------------------------------------------------
ALERT_NORMAL = "NORMAL"         # Everything is fine
ALERT_WARNING = "WARNING"       # Power is above alert threshold
ALERT_CRITICAL = "CRITICAL"     # Power is above overload threshold (dangerous)
ALERT_ENERGY_LIMIT = "ENERGY_LIMIT"  # Daily energy budget exceeded


class AlertEngine:
    """
    Alert Engine for monitoring energy consumption thresholds.
    
    This class checks current power and energy readings against
    configured thresholds and generates appropriate alerts.
    
    Usage:
        engine = AlertEngine()
        alert = engine.check(power=2500.0, daily_energy=12.0)
        if alert['severity'] != 'NORMAL':
            print(f"⚠️ ALERT: {alert['message']}")
    """

    def __init__(self,
                 power_threshold: float = POWER_ALERT_THRESHOLD,
                 overload_threshold: float = OVERLOAD_THRESHOLD,
                 daily_limit: float = DAILY_ENERGY_LIMIT):
        """
        Initialize the Alert Engine.
        
        Args:
            power_threshold: Power level (W) to trigger WARNING
            overload_threshold: Power level (W) to trigger CRITICAL
            daily_limit: Daily energy limit (kWh) to trigger ENERGY_LIMIT
        """
        self.power_threshold = power_threshold
        self.overload_threshold = overload_threshold
        self.daily_limit = daily_limit

        # Alert history log
        self.alert_history = []

        # Track last alert to avoid spamming same alert
        self.last_alert_severity = ALERT_NORMAL

    def check_overload(self, power: float) -> bool:
        """
        Check if power exceeds the overload (critical) threshold.
        
        Args:
            power: Current power consumption in Watts
        
        Returns:
            True if power exceeds overload threshold
        """
        return power >= self.overload_threshold

    def check_high_consumption(self, power: float) -> bool:
        """
        Check if power exceeds the warning threshold.
        
        Args:
            power: Current power consumption in Watts
        
        Returns:
            True if power exceeds warning threshold
        """
        return power >= self.power_threshold

    def check_daily_limit(self, daily_energy_kwh: float) -> bool:
        """
        Check if daily energy consumption exceeds the budget.
        
        Args:
            daily_energy_kwh: Total energy consumed today in kWh
        
        Returns:
            True if daily limit is exceeded
        """
        return daily_energy_kwh >= self.daily_limit

    def generate_alert(self, severity: str, power: float,
                       threshold: float, message: str) -> dict:
        """
        Generate a structured alert dictionary.
        
        Args:
            severity: Alert severity level (WARNING, CRITICAL, etc.)
            power: Current power value that triggered the alert
            threshold: The threshold that was exceeded
            message: Human-readable alert message
        
        Returns:
            Alert dictionary with all relevant information
        """
        alert = {
            "severity": severity,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "epoch": time.time(),
            "power": round(power, 2),
            "threshold": round(threshold, 2),
            "message": message,
        }

        # Add to history
        self.alert_history.append(alert)

        return alert

    def check(self, power: float, daily_energy: float = 0.0) -> dict:
        """
        Main alert checking method. Evaluates all thresholds and returns
        the highest-priority alert.
        
        Priority order: CRITICAL > ENERGY_LIMIT > WARNING > NORMAL
        
        Args:
            power: Current power consumption in Watts
            daily_energy: Total energy consumed today in kWh
        
        Returns:
            Alert dictionary with severity and message
        
        Example:
            >>> engine = AlertEngine()
            >>> alert = engine.check(power=4000.0)
            >>> print(alert['severity'])
            CRITICAL
        """
        # Check CRITICAL (Overload) - Highest Priority
        if self.check_overload(power):
            alert = self.generate_alert(
                severity=ALERT_CRITICAL,
                power=power,
                threshold=self.overload_threshold,
                message=(
                    f"🔴 CRITICAL OVERLOAD! Power consumption is {power:.0f}W "
                    f"(Limit: {self.overload_threshold:.0f}W). "
                    f"Risk of circuit damage! Disconnect heavy appliances immediately."
                )
            )
            self.last_alert_severity = ALERT_CRITICAL
            return alert

        # Check daily energy limit
        if self.check_daily_limit(daily_energy):
            alert = self.generate_alert(
                severity=ALERT_ENERGY_LIMIT,
                power=power,
                threshold=self.daily_limit,
                message=(
                    f"🟠 DAILY LIMIT EXCEEDED! Today's consumption: {daily_energy:.2f} kWh "
                    f"(Budget: {self.daily_limit:.1f} kWh). "
                    f"Estimated extra cost: {CURRENCY_SYMBOL}"
                    f"{((daily_energy - self.daily_limit) * 8):.2f}"
                )
            )
            self.last_alert_severity = ALERT_ENERGY_LIMIT
            return alert

        # Check WARNING (High Consumption)
        if self.check_high_consumption(power):
            alert = self.generate_alert(
                severity=ALERT_WARNING,
                power=power,
                threshold=self.power_threshold,
                message=(
                    f"🟡 HIGH CONSUMPTION! Power: {power:.0f}W "
                    f"(Threshold: {self.power_threshold:.0f}W). "
                    f"Consider turning off non-essential appliances."
                )
            )
            self.last_alert_severity = ALERT_WARNING
            return alert

        # Everything is normal
        normal = {
            "severity": ALERT_NORMAL,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "epoch": time.time(),
            "power": round(power, 2),
            "threshold": self.power_threshold,
            "message": f"✅ Normal operation. Power: {power:.0f}W",
        }
        self.last_alert_severity = ALERT_NORMAL
        return normal

    def get_alert_summary(self) -> dict:
        """
        Get a summary of all alerts generated during this session.
        
        Returns:
            Dictionary with alert counts by severity
        """
        summary = {
            ALERT_CRITICAL: 0,
            ALERT_WARNING: 0,
            ALERT_ENERGY_LIMIT: 0,
            ALERT_NORMAL: 0,
            "total_alerts": len(self.alert_history),
        }

        for alert in self.alert_history:
            severity = alert.get("severity", ALERT_NORMAL)
            if severity in summary:
                summary[severity] += 1

        return summary

    def get_recent_alerts(self, count: int = 5) -> list:
        """
        Get the most recent alerts.
        
        Args:
            count: Number of recent alerts to return
        
        Returns:
            List of recent alert dictionaries
        """
        return self.alert_history[-count:]

    def clear_history(self):
        """Clear the alert history."""
        self.alert_history = []


# ============================================================================
# Quick Test (Run this file directly to verify alert logic)
# ============================================================================
if __name__ == "__main__":
    print("=" * 60)
    print("  Alert Engine - Unit Tests")
    print("=" * 60)

    engine = AlertEngine()

    # Test 1: Normal power
    alert1 = engine.check(power=500.0)
    print(f"\n[Test 1] Power=500W  → {alert1['severity']}: {alert1['message']}")
    assert alert1["severity"] == ALERT_NORMAL

    # Test 2: High consumption
    alert2 = engine.check(power=2500.0)
    print(f"[Test 2] Power=2500W → {alert2['severity']}: {alert2['message']}")
    assert alert2["severity"] == ALERT_WARNING

    # Test 3: Overload
    alert3 = engine.check(power=4000.0)
    print(f"[Test 3] Power=4000W → {alert3['severity']}: {alert3['message']}")
    assert alert3["severity"] == ALERT_CRITICAL

    # Test 4: Daily limit exceeded
    alert4 = engine.check(power=500.0, daily_energy=16.0)
    print(f"[Test 4] Energy=16kWh → {alert4['severity']}: {alert4['message']}")
    assert alert4["severity"] == ALERT_ENERGY_LIMIT

    # Test 5: Alert summary
    summary = engine.get_alert_summary()
    print(f"\n[Test 5] Alert Summary: {summary}")

    print("\n✅ All tests passed!")
