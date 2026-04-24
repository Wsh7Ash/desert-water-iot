"""Water monitoring sensor management and data collection."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Optional
import random


@dataclass
class SensorReading:
    """A single sensor reading."""

    sensor_id: str
    sensor_type: str
    value: float
    unit: str
    timestamp: datetime = field(default_factory=datetime.utcnow)
    location: str = ""
    status: str = "ok"  # ok, warning, error


@dataclass
class AggregateReading:
    """Aggregated readings from all sensors."""

    flow_rate: float = 0.0
    pressure: float = 0.0
    ph: float = 0.0
    ec: float = 0.0
    temperature: float = 0.0
    water_level: float = 0.0
    turbidity: float = 0.0
    readings: List[SensorReading] = field(default_factory=list)
    timestamp: datetime = field(default_factory=datetime.utcnow)


# Sensor type configurations
SENSOR_CONFIGS = {
    "flow": {"unit": "L/min", "min": 0.0, "max": 100.0, "normal_range": (5.0, 50.0)},
    "pressure": {"unit": "bar", "min": 0.0, "max": 10.0, "normal_range": (2.0, 6.0)},
    "ph": {"unit": "pH", "min": 0.0, "max": 14.0, "normal_range": (5.5, 7.5)},
    "ec": {"unit": "mS/cm", "min": 0.0, "max": 5.0, "normal_range": (1.0, 3.0)},
    "temperature": {"unit": "°C", "min": -10.0, "max": 60.0, "normal_range": (15.0, 35.0)},
    "water_level": {"unit": "%", "min": 0.0, "max": 100.0, "normal_range": (20.0, 90.0)},
    "turbidity": {"unit": "NTU", "min": 0.0, "max": 1000.0, "normal_range": (0.0, 5.0)},
}


class WaterMonitor:
    """Monitor water sensors and collect readings.

    Supports both real IoT sensor connections (via MQTT/HTTP)
    and simulated data for testing and development.

    Args:
        sensors: List of sensor types to monitor.
        mqtt_broker: MQTT broker URL for real sensor data.
        simulate: Whether to use simulated sensor data.
    """

    def __init__(
        self,
        sensors: Optional[List[str]] = None,
        mqtt_broker: Optional[str] = None,
        simulate: bool = True,
    ):
        self.sensors = sensors or ["flow", "pressure", "ph", "ec"]
        self.mqtt_broker = mqtt_broker
        self.simulate = simulate
        self._readings: List[SensorReading] = []
        self._subscribers = []

    def read_sensor(self, sensor_type: str, sensor_id: Optional[str] = None) -> SensorReading:
        """Read a single sensor value.

        Args:
            sensor_type: Type of sensor (flow, pressure, ph, ec, etc.).
            sensor_id: Optional specific sensor ID.

        Returns:
            SensorReading with current value.
        """
        sid = sensor_id or f"{sensor_type}_main"
        config = SENSOR_CONFIGS.get(sensor_type, {"unit": "unknown", "normal_range": (0, 100)})

        if self.simulate:
            value = self._simulate_reading(sensor_type, config)
            status = "ok"
        else:
            value = self._read_real_sensor(sid)
            status = self._check_status(value, config)

        reading = SensorReading(
            sensor_id=sid,
            sensor_type=sensor_type,
            value=round(value, 2),
            unit=config["unit"],
            status=status,
        )
        self._readings.append(reading)
        return reading

    def read_all(self) -> AggregateReading:
        """Read all configured sensors.

        Returns:
            AggregateReading with all sensor values.
        """
        readings = []
        values = {}
        for sensor_type in self.sensors:
            reading = self.read_sensor(sensor_type)
            readings.append(reading)
            values[sensor_type] = reading.value

        return AggregateReading(
            flow_rate=values.get("flow", 0.0),
            pressure=values.get("pressure", 0.0),
            ph=values.get("ph", 0.0),
            ec=values.get("ec", 0.0),
            temperature=values.get("temperature", 0.0),
            water_level=values.get("water_level", 0.0),
            turbidity=values.get("turbidity", 0.0),
            readings=readings,
        )

    def get_history(self, sensor_id: str, limit: int = 100) -> List[SensorReading]:
        """Get historical readings for a sensor."""
        return [r for r in self._readings if r.sensor_id == sensor_id][-limit:]

    def _simulate_reading(self, sensor_type: str, config: dict) -> float:
        """Generate a simulated sensor reading within normal range."""
        normal_min, normal_max = config["normal_range"]
        # Add some noise for realism
        center = (normal_min + normal_max) / 2
        spread = (normal_max - normal_min) / 4
        return center + random.gauss(0, spread)

    def _read_real_sensor(self, sensor_id: str) -> float:
        """Read from a real sensor via MQTT or HTTP."""
        if self.mqtt_broker:
            return self._read_mqtt(sensor_id)
        raise ConnectionError(f"No MQTT broker configured for sensor {sensor_id}")

    def _read_mqtt(self, sensor_id: str) -> float:
        """Read sensor value from MQTT broker."""
        import paho.mqtt.client as mqtt
        # Placeholder for MQTT integration
        raise NotImplementedError("MQTT integration requires broker setup")

    def _check_status(self, value: float, config: dict) -> str:
        """Check if a reading is within normal range."""
        normal_min, normal_max = config["normal_range"]
        if value < config["min"] or value > config["max"]:
            return "error"
        if value < normal_min or value > normal_max:
            return "warning"
        return "ok"
