# Desert Water-IoT Monitoring Framework

[![Python](https://img.shields.io/pypi/pyversions/desert-water-iot.svg)](https://pypi.org/project/desert-water-iot/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Contributions Welcome](https://img.shields.io/badge/contributions-welcome-brightgreen.svg)](CONTRIBUTING.md)

Open-source IoT dashboard for **smart water metering, leak detection, and hydroponics optimization** using satellite/open weather data. Designed for water-scarce desert environments in Jordan and the Gulf.

> Directly tackles water scarcity and WEFE (Water-Energy-Food-Ecosystem) nexus projects in Jordan (hydroponics farms) and Gulf desalination efficiency.

## 🌍 Why This Project?

- **Water scarcity**: Jordan is one of the most water-scarce countries; Gulf states depend on desalination
- **Agricultural waste**: Hydroponics farms need precise monitoring to optimize water usage
- **Leak detection**: Up to 30% of water is lost to leaks in aging infrastructure
- **Government alignment**: Supports Jordan's National Water Strategy, Saudi Green Initiative, UAE Water Security Strategy 2036

## ✨ Features

| Feature | Description |
|---------|-------------|
| 💧 **Smart Water Metering** | Monitor water flow, pressure, and quality from IoT sensors |
| 🔍 **Leak Detection** | ML-based anomaly detection for pipe leaks |
| 🌱 **Hydroponics Optimizer** | Optimize nutrient delivery, pH, and EC for hydroponic systems |
| 🛰️ **Satellite Integration** | Pull NDVI, soil moisture, and evapotranspiration from open satellite data |
| 🌤️ **Weather Integration** | Open-Meteo / local meteo APIs for weather-aware irrigation |
| 📊 **Streamlit Dashboard** | Real-time monitoring dashboard with alerts |
| 🔌 **Hardware-Agnostic** | ESP32/Arduino sensor modules with pluggable drivers |
| 📡 **Node-RED Flows** | Pre-built Node-RED flows for sensor data routing |

## 🏗️ Architecture

```
┌─────────────┐    ┌──────────────┐    ┌─────────────────┐
│  IoT Sensors │───▶│   MQTT/HTTP  │───▶│  Python Backend │
│  (ESP32/Arp) │    │   Broker     │    │  (FastAPI)      │
└─────────────┘    └──────────────┘    └────────┬────────┘
                                                │
                    ┌──────────────┐    ┌────────▼────────┐
                    │  InfluxDB    │◀───│  Data Pipeline   │
                    │  (TimeSeries)│    │  (Processing)    │
                    └──────┬───────┘    └────────┬────────┘
                           │                     │
                    ┌──────▼───────┐    ┌────────▼────────┐
                    │  Streamlit   │    │  ML Models       │
                    │  Dashboard   │    │  (Leak/Anomaly)  │
                    └──────────────┘    └─────────────────┘
```

## 📦 Installation

```bash
pip install desert-water-iot
```

For development:
```bash
pip install desert-water-iot[dev]
```

## 🚀 Quick Start

### Start the Backend

```bash
desert-water-api --host 0.0.0.0 --port 8000
```

### Launch the Dashboard

```bash
desert-water-dashboard
```

### Monitor Sensors (Python)

```python
from desert_water_iot import WaterMonitor, LeakDetector

# Initialize monitor
monitor = WaterMonitor(sensors=["flow", "pressure", "ph", "ec"])

# Read sensor data
data = monitor.read_all()
print(f"Flow rate: {data.flow_rate} L/min")
print(f"Pressure: {data.pressure} bar")
print(f"pH: {data.ph}")

# Leak detection
detector = LeakDetector()
result = detector.analyze(data)
if result.leak_detected:
    print(f"⚠️ Leak detected! Severity: {result.severity}")
```

### Hydroponics Optimization

```python
from desert_water_iot import HydroponicsOptimizer

optimizer = HydroponicsOptimizer(crop="lettuce")
recommendations = optimizer.optimize(
    current_ph=6.2,
    current_ec=1.8,
    current_temp=24.5,
    water_level=75.0,
)
print(recommendations)
# {ph_adjustment: -0.2, ec_adjustment: +0.3, irrigation_minutes: 15, ...}
```

### Satellite Data Integration

```python
from desert_water_iot.satellite import NDVIData, SoilMoisture

ndvi = NDVIData(region="jordan_valley")
data = ndvi.fetch(date_range="30d")
print(f"Average NDVI: {data.mean:.3f}")

moisture = SoilMoisture(region="riyadh")
data = moisture.fetch()
print(f"Soil moisture: {data.mean:.2f} m³/m³")
```

## 🔌 Sensor Configuration

```yaml
# config/sensors.yaml
sensors:
  - id: flow_main
    type: flow_meter
    pin: GPIO34
    unit: L/min
    interval: 5s
    
  - id: pressure_main
    type: pressure_sensor
    pin: GPIO35
    unit: bar
    interval: 10s
    
  - id: ph_tank_1
    type: ph_sensor
    pin: GPIO36
    unit: pH
    interval: 30s
    
  - id: ec_tank_1
    type: ec_sensor
    pin: GPIO39
    unit: mS/cm
    interval: 30s
```

## 📡 REST API

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/sensors` | GET | List all sensors |
| `/sensors/{id}/data` | GET | Get sensor time-series data |
| `/sensors/{id}/data` | POST | Submit sensor reading |
| `/leak/detect` | POST | Run leak detection analysis |
| `/hydroponics/optimize` | POST | Get hydroponics recommendations |
| `/satellite/ndvi` | GET | Fetch NDVI data |
| `/satellite/soil-moisture` | GET | Fetch soil moisture data |
| `/weather` | GET | Current weather for location |
| `/alerts` | GET | List active alerts |

## 🤝 Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

**Good first issues:**
- Add new sensor driver (e.g., turbidity, dissolved oxygen)
- Add Node-RED flow for a new sensor type
- Improve hydroponics crop profiles
- Add Arabic UI translations

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.

## 🏷️ Tags

`#Vision2030` `#WaterSecurity` `#IoT` `#Hydroponics` `#MENA` `#WEFE`

## 🙏 Acknowledgments

- [Open-Meteo](https://open-meteo.com/) — Free weather API
- [Sentinel Hub](https://apps.sentinel-hub.com/) — Open satellite data
- [InfluxDB](https://www.influxdata.com/) — Time-series database
- [Node-RED](https://nodered.org/) — Flow-based programming

## 📬 Contact

- GitHub: [@Wsh7Ash](https://github.com/Wsh7Ash)
- Open an [Issue](https://github.com/Wsh7Ash/desert-water-iot/issues)
