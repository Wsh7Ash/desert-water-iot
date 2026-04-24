"""Desert Water-IoT Monitoring Framework."""

__version__ = "0.1.0"

from desert_water_iot.core.monitor import WaterMonitor
from desert_water_iot.core.leak_detector import LeakDetector
from desert_water_iot.core.hydroponics import HydroponicsOptimizer

__all__ = ["WaterMonitor", "LeakDetector", "HydroponicsOptimizer"]
