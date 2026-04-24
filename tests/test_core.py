"""Tests for Desert Water-IoT Monitoring Framework."""

from desert_water_iot.core.monitor import WaterMonitor, SensorReading, SENSOR_CONFIGS
from desert_water_iot.core.leak_detector import LeakDetector
from desert_water_iot.core.hydroponics import HydroponicsOptimizer, CROP_PROFILES
from desert_water_iot.satellite import NDVIData, SoilMoisture, REGION_COORDS
from desert_water_iot.datasets import list_available_datasets, load_dialect_corpus


class TestWaterMonitor:
    def setup_method(self):
        self.monitor = WaterMonitor(simulate=True)

    def test_read_sensor(self):
        reading = self.monitor.read_sensor("flow")
        assert reading.sensor_type == "flow"
        assert reading.value > 0
        assert reading.unit == "L/min"

    def test_read_all(self):
        data = self.monitor.read_all()
        assert data.flow_rate > 0
        assert data.pressure > 0
        assert data.ph > 0

    def test_sensor_configs(self):
        assert "flow" in SENSOR_CONFIGS
        assert "pressure" in SENSOR_CONFIGS
        assert "ph" in SENSOR_CONFIGS

    def test_history(self):
        self.monitor.read_sensor("flow")
        self.monitor.read_sensor("flow")
        history = self.monitor.get_history("flow_main")
        assert len(history) >= 2


class TestLeakDetector:
    def setup_method(self):
        self.detector = LeakDetector()
        baseline = [{"flow_rate": 20 + i * 0.5, "pressure": 4.0 + i * 0.1} for i in range(20)]
        self.detector.calibrate(baseline)

    def test_no_leak(self):
        result = self.detector.analyze({"flow_rate": 22.0, "pressure": 4.2})
        assert not result.leak_detected or result.severity in ("none", "low")

    def test_critical_leak(self):
        result = self.detector.analyze({"flow_rate": 60.0, "pressure": 1.0})
        assert result.leak_detected
        assert result.severity in ("high", "critical")

    def test_anomaly_score(self):
        result = self.detector.analyze({"flow_rate": 22.0, "pressure": 4.0})
        assert result.anomaly_score >= 0

    def test_no_baseline(self):
        detector = LeakDetector()
        result = detector.analyze({"flow_rate": 20.0, "pressure": 4.0})
        assert not result.leak_detected
        assert result.confidence == 0.0


class TestHydroponicsOptimizer:
    def test_lettuce_optimal(self):
        optimizer = HydroponicsOptimizer(crop="lettuce")
        result = optimizer.optimize(current_ph=6.0, current_ec=1.0, current_temp=22.0, water_level=80.0)
        assert result.status == "ok"
        assert len(result.alerts) == 0

    def test_ph_too_high(self):
        optimizer = HydroponicsOptimizer(crop="lettuce")
        result = optimizer.optimize(current_ph=8.0, current_ec=1.0, current_temp=22.0, water_level=80.0)
        assert result.status == "warning"
        assert result.ph_adjustment < 0

    def test_ec_too_low(self):
        optimizer = HydroponicsOptimizer(crop="tomato")
        result = optimizer.optimize(current_ph=6.0, current_ec=0.5, current_temp=25.0, water_level=80.0)
        assert result.ec_adjustment > 0

    def test_low_water_level(self):
        optimizer = HydroponicsOptimizer(crop="lettuce")
        result = optimizer.optimize(current_ph=6.0, current_ec=1.0, current_temp=22.0, water_level=15.0)
        assert result.status == "critical"

    def test_invalid_crop(self):
        try:
            HydroponicsOptimizer(crop="wheat")
            assert False, "Should raise ValueError"
        except ValueError:
            pass

    def test_crop_profiles_exist(self):
        assert "lettuce" in CROP_PROFILES
        assert "tomato" in CROP_PROFILES


class TestSatelliteData:
    def test_ndvi_fetch(self):
        ndvi = NDVIData(region="jordan_valley")
        data = ndvi.fetch(date_range="7d")
        assert len(data.points) == 7
        assert 0 <= data.mean <= 1

    def test_soil_moisture_fetch(self):
        sm = SoilMoisture(region="riyadh")
        data = sm.fetch()
        assert len(data.points) > 0
        assert data.mean >= 0

    def test_region_coords(self):
        assert "jordan_valley" in REGION_COORDS
        assert "riyadh" in REGION_COORDS
        assert "dubai" in REGION_COORDS

    def test_trend_property(self):
        ndvi = NDVIData(region="amman")
        data = ndvi.fetch(date_range="30d")
        assert data.trend in ("increasing", "decreasing", "stable")
