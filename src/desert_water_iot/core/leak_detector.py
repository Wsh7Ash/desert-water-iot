"""ML-based leak detection for water distribution systems."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Optional
import numpy as np


@dataclass
class LeakResult:
    """Result of leak detection analysis."""

    leak_detected: bool
    severity: str  # 'none', 'low', 'medium', 'high', 'critical'
    confidence: float
    location_hint: str = ""
    estimated_loss_lph: float = 0.0  # liters per hour
    anomaly_score: float = 0.0
    details: Dict = field(default_factory=dict)


# Thresholds for leak detection
LEAK_THRESHOLDS = {
    "flow_deviation": {
        "low": 0.10,      # 10% deviation from normal
        "medium": 0.25,   # 25% deviation
        "high": 0.50,     # 50% deviation
        "critical": 0.75, # 75% deviation
    },
    "pressure_drop": {
        "low": 0.5,       # 0.5 bar drop
        "medium": 1.0,
        "high": 2.0,
        "critical": 3.0,
    },
    "flow_at_zero_pressure": 0.5,  # L/min flow when pressure near zero = leak
}

# Normal operating ranges by time of day (desert climate patterns)
DEMAND_PATTERNS = {
    "peak_morning": {"hours": (6, 9), "flow_multiplier": 1.5},
    "midday": {"hours": (9, 15), "flow_multiplier": 1.2},
    "peak_evening": {"hours": (15, 22), "flow_multiplier": 1.8},
    "night": {"hours": (22, 6), "flow_multiplier": 0.3},
}


class LeakDetector:
    """Detect water leaks using ML-based anomaly detection.

    Combines rule-based thresholds with statistical anomaly detection
    to identify leaks in water distribution systems.

    Args:
        sensitivity: Detection sensitivity ('low', 'medium', 'high').
        min_readings: Minimum readings needed before detection.
    """

    def __init__(self, sensitivity: str = "medium", min_readings: int = 10):
        self.sensitivity = sensitivity
        self.min_readings = min_readings
        self._history: List[Dict] = []
        self._baseline: Optional[Dict] = None

        sensitivity_map = {"low": 1.5, "medium": 1.0, "high": 0.7}
        self._sensitivity_factor = sensitivity_map.get(sensitivity, 1.0)

    def calibrate(self, normal_readings: List[Dict]):
        """Calibrate the detector with known-normal readings.

        Args:
            normal_readings: List of reading dicts with 'flow_rate' and 'pressure'.
        """
        if len(normal_readings) < self.min_readings:
            return

        flows = [r.get("flow_rate", 0) for r in normal_readings]
        pressures = [r.get("pressure", 0) for r in normal_readings]

        self._baseline = {
            "flow_mean": np.mean(flows),
            "flow_std": np.std(flows) or 1.0,
            "pressure_mean": np.mean(pressures),
            "pressure_std": np.std(pressures) or 0.5,
            "flow_min": np.min(flows),
            "flow_max": np.max(flows),
            "pressure_min": np.min(pressures),
            "pressure_max": np.max(pressures),
        }

    def analyze(self, reading, historical: Optional[List[Dict]] = None) -> LeakResult:
        """Analyze a reading for potential leaks.

        Args:
            reading: Current sensor reading (AggregateReading or dict).
            historical: Optional list of recent readings for context.

        Returns:
            LeakResult with leak detection details.
        """
        flow = getattr(reading, "flow_rate", None) or reading.get("flow_rate", 0)
        pressure = getattr(reading, "pressure", None) or reading.get("pressure", 0)
        ph = getattr(reading, "ph", None) or reading.get("ph", 7.0)

        if self._baseline is None and historical:
            self.calibrate(historical)

        if self._baseline is None:
            return LeakResult(
                leak_detected=False,
                severity="none",
                confidence=0.0,
                details={"message": "Not enough baseline data. Calibrate first."},
            )

        # Rule-based checks
        flow_deviation = abs(flow - self._baseline["flow_mean"]) / self._baseline["flow_std"]
        pressure_deviation = abs(pressure - self._baseline["pressure_mean"]) / self._baseline["pressure_std"]

        # Statistical anomaly score (Z-score based)
        flow_zscore = (flow - self._baseline["flow_mean"]) / self._baseline["flow_std"]
        pressure_zscore = (pressure - self._baseline["pressure_mean"]) / self._baseline["pressure_std"]
        anomaly_score = max(abs(flow_zscore), abs(pressure_zscore))

        # Night flow check (high flow at night = likely leak)
        hour = datetime.utcnow().hour
        is_night = 22 <= hour or hour < 6
        night_flow_anomaly = False
        if is_night and flow > self._baseline["flow_mean"] * 0.5:
            night_flow_anomaly = True

        # Pressure drop with sustained flow = leak indicator
        pressure_flow_leak = (
            pressure < self._baseline["pressure_mean"] - self._baseline["pressure_std"]
            and flow > self._baseline["flow_mean"]
        )

        # Severity determination
        severity = "none"
        leak_detected = False

        adjusted_threshold = anomaly_score / self._sensitivity_factor

        if adjusted_threshold > 3.0 or (night_flow_anomaly and pressure_flow_leak):
            severity = "critical"
            leak_detected = True
        elif adjusted_threshold > 2.5 or pressure_flow_leak:
            severity = "high"
            leak_detected = True
        elif adjusted_threshold > 2.0 or night_flow_anomaly:
            severity = "medium"
            leak_detected = True
        elif adjusted_threshold > 1.5:
            severity = "low"
            leak_detected = True

        # Estimate water loss
        estimated_loss = 0.0
        if leak_detected:
            excess_flow = max(0, flow - self._baseline["flow_mean"])
            estimated_loss = excess_flow * 60  # L/h

        confidence = min(1.0, anomaly_score / 4.0) if leak_detected else 0.0

        return LeakResult(
            leak_detected=leak_detected,
            severity=severity,
            confidence=round(confidence, 3),
            location_hint="downstream" if pressure_flow_leak else "unknown",
            estimated_loss_lph=round(estimated_loss, 2),
            anomaly_score=round(anomaly_score, 3),
            details={
                "flow_zscore": round(flow_zscore, 3),
                "pressure_zscore": round(pressure_zscore, 3),
                "night_flow_anomaly": night_flow_anomaly,
                "pressure_flow_leak": pressure_flow_leak,
            },
        )
