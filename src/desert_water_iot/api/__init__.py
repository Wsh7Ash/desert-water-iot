"""FastAPI server for Desert Water-IoT Monitoring Framework."""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import Dict, List, Optional
import uvicorn


app = FastAPI(
    title="Desert Water-IoT API",
    description="IoT monitoring API for smart water metering, leak detection, and hydroponics optimization",
    version="0.1.0",
    license_info={"name": "MIT"},
)


class SensorDataInput(BaseModel):
    sensor_id: str
    sensor_type: str
    value: float
    unit: str = ""
    location: str = ""


class LeakAnalysisInput(BaseModel):
    flow_rate: float = Field(..., description="Current flow rate (L/min)")
    pressure: float = Field(..., description="Current pressure (bar)")
    ph: float = Field(default=7.0, description="Current pH")
    ec: float = Field(default=1.5, description="Current EC (mS/cm)")
    temperature: float = Field(default=25.0, description="Water temperature (°C)")


class HydroponicsInput(BaseModel):
    current_ph: float
    current_ec: float
    current_temp: float
    water_level: float
    crop: str = "lettuce"
    ambient_temp: Optional[float] = None
    humidity: Optional[float] = None


class HealthResponse(BaseModel):
    status: str
    version: str


@app.get("/health", response_model=HealthResponse)
async def health_check():
    return HealthResponse(status="healthy", version="0.1.0")


@app.get("/sensors")
async def list_sensors():
    from desert_water_iot.core.monitor import SENSOR_CONFIGS
    return {"sensors": list(SENSOR_CONFIGS.keys()), "configs": SENSOR_CONFIGS}


@app.post("/sensors/{sensor_id}/data")
async def submit_sensor_data(sensor_id: str, data: SensorDataInput):
    from desert_water_iot.core.monitor import SensorReading
    reading = SensorReading(
        sensor_id=data.sensor_id,
        sensor_type=data.sensor_type,
        value=data.value,
        unit=data.unit,
        location=data.location,
    )
    return {"status": "recorded", "sensor_id": sensor_id, "value": data.value}


@app.post("/leak/detect")
async def detect_leak(input: LeakAnalysisInput):
    from desert_water_iot.core.leak_detector import LeakDetector
    detector = LeakDetector()
    reading = {
        "flow_rate": input.flow_rate,
        "pressure": input.pressure,
        "ph": input.ph,
        "ec": input.ec,
        "temperature": input.temperature,
    }
    result = detector.analyze(reading)
    return {
        "leak_detected": result.leak_detected,
        "severity": result.severity,
        "confidence": result.confidence,
        "estimated_loss_lph": result.estimated_loss_lph,
        "anomaly_score": result.anomaly_score,
        "details": result.details,
    }


@app.post("/hydroponics/optimize")
async def optimize_hydroponics(input: HydroponicsInput):
    from desert_water_iot.core.hydroponics import HydroponicsOptimizer
    optimizer = HydroponicsOptimizer(crop=input.crop)
    result = optimizer.optimize(
        current_ph=input.current_ph,
        current_ec=input.current_ec,
        current_temp=input.current_temp,
        water_level=input.water_level,
        ambient_temp=input.ambient_temp,
        humidity=input.humidity,
    )
    return {
        "ph_adjustment": result.ph_adjustment,
        "ec_adjustment": result.ec_adjustment,
        "irrigation_minutes": result.irrigation_minutes,
        "nutrient_dose_ml": result.nutrient_dose_ml,
        "alerts": result.alerts,
        "water_saving_estimate": result.water_saving_estimate,
        "status": result.status,
    }


@app.get("/satellite/ndvi")
async def get_ndvi(region: str = "jordan_valley", date_range: str = "30d"):
    from desert_water_iot.satellite import NDVIData
    ndvi = NDVIData(region=region)
    data = ndvi.fetch(date_range=date_range)
    return {
        "region": data.region,
        "data_type": data.data_type,
        "mean": data.mean,
        "min": data.min,
        "max": data.max,
        "trend": data.trend,
        "points": [{"date": p.date, "value": p.value} for p in data.points[-10:]],
    }


@app.get("/satellite/soil-moisture")
async def get_soil_moisture(region: str = "riyadh", depth: str = "0-10cm"):
    from desert_water_iot.satellite import SoilMoisture
    sm = SoilMoisture(region=region)
    data = sm.fetch(depth=depth)
    return {
        "region": data.region,
        "mean": data.mean,
        "trend": data.trend,
        "points": [{"date": p.date, "value": p.value} for p in data.points[-10:]],
    }


@app.get("/weather")
async def get_weather(region: str = "amman"):
    from desert_water_iot.satellite import REGION_COORDS
    coords = REGION_COORDS.get(region, {"lat": 31.95, "lon": 35.93})
    return {"region": region, "lat": coords["lat"], "lon": coords["lon"], "status": "use_open_meteo_api"}


@app.get("/alerts")
async def list_alerts():
    return {"alerts": [], "message": "No active alerts"}


def main():
    uvicorn.run("desert_water_iot.api:app", host="0.0.0.0", port=8000, reload=True)


if __name__ == "__main__":
    main()
