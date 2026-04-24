"""Core monitoring, leak detection, and hydroponics modules."""

from desert_water_iot.core.monitor import WaterMonitor, SensorReading
from desert_water_iot.core.leak_detector import LeakDetector, LeakResult
from desert_water_iot.core.hydroponics import HydroponicsOptimizer

__all__ = ["WaterMonitor", "SensorReading", "LeakDetector", "LeakResult", "HydroponicsOptimizer"]
