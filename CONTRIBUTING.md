# Contributing to Desert Water-IoT Monitoring Framework

Thank you for contributing! We welcome hardware drivers, ML models, dashboard improvements, and new region support.

## 🌍 Ways to Contribute

- **Add sensor drivers**: Turbidity, dissolved oxygen, humidity, etc.
- **Add Node-RED flows**: Pre-built flows for new sensor types or protocols
- **Improve ML models**: Better leak detection, anomaly prediction
- **Add crop profiles**: New hydroponics crop configurations
- **Add regions**: New MENA region coordinates and weather patterns
- **Translate UI**: Arabic dashboard translations
- **Documentation**: Fix typos, add examples, translate to Arabic

## 🛠️ Development Setup

```bash
git clone https://github.com/Wsh7Ash/desert-water-iot.git
cd desert-water-iot
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -e ".[dev]"
pytest
```

## 📝 Adding a New Sensor Driver

1. Add sensor config to `src/desert_water_iot/core/monitor.py` in `SENSOR_CONFIGS`
2. Implement the driver in `src/desert_water_iot/drivers/`
3. Add Node-RED flow in `flows/`
4. Add tests
5. Update README

## 🏗️ Pull Request Process

1. Fork → Feature branch → PR
2. Use conventional commits (`feat:`, `fix:`, `docs:`)
3. Include tests for new features
4. Update documentation

## 🏷️ Issue Labels

| Label | Description |
|-------|-------------|
| `good first issue` | Beginner-friendly |
| `MENA-specific` | Region-specific features |
| `sensor-driver` | New sensor integration |
| `ml-model` | ML model improvements |
| `dashboard` | UI/dashboard changes |
| `documentation` | Docs improvements |

## 📜 Code of Conduct

Be respectful, inclusive, and constructive. Welcome newcomers.
