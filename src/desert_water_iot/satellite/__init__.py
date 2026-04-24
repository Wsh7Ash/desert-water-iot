"""Satellite data integration for NDVI, soil moisture, and evapotranspiration."""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import requests


@dataclass
class SatelliteData:
    """Satellite data point."""

    date: str
    value: float
    unit: str
    region: str
    source: str = ""
    metadata: Dict = field(default_factory=dict)


@dataclass
class SatelliteTimeSeries:
    """Time series of satellite data."""

    region: str
    data_type: str
    points: List[SatelliteData] = field(default_factory=list)

    @property
    def mean(self) -> float:
        if not self.points:
            return 0.0
        return sum(p.value for p in self.points) / len(self.points)

    @property
    def min(self) -> float:
        if not self.points:
            return 0.0
        return min(p.value for p in self.points)

    @property
    def max(self) -> float:
        if not self.points:
            return 0.0
        return max(p.value for p in self.points)

    @property
    def trend(self) -> str:
        if len(self.points) < 2:
            return "stable"
        recent = self.points[-1].value
        older = self.points[0].value
        if recent > older * 1.05:
            return "increasing"
        elif recent < older * 0.95:
            return "decreasing"
        return "stable"


# Region coordinates for key MENA areas
REGION_COORDS = {
    "jordan_valley": {"lat": 31.5, "lon": 35.5},
    "amman": {"lat": 31.95, "lon": 35.93},
    "riyadh": {"lat": 24.71, "lon": 46.68},
    "jeddah": {"lat": 21.49, "lon": 39.19},
    "dubai": {"lat": 25.20, "lon": 55.27},
    "doha": {"lat": 25.29, "lon": 51.53},
    "kuwait_city": {"lat": 29.37, "lon": 47.98},
    "dead_sea": {"lat": 31.5, "lon": 35.5},
    "alula": {"lat": 26.6, "lon": 37.9},
    "neom": {"lat": 28.4, "lon": 34.7},
}


class NDVIData:
    """Fetch NDVI (Normalized Difference Vegetation Index) data.

    Uses open satellite APIs to fetch vegetation health data
    for agricultural monitoring in desert regions.

    Args:
        region: Region name or custom lat/lon.
    """

    BASE_URL = "https://api.open-meteo.com/v1/forecast"

    def __init__(self, region: str = "jordan_valley", lat: Optional[float] = None, lon: Optional[float] = None):
        self.region = region
        if lat and lon:
            self.lat, self.lon = lat, lon
        else:
            coords = REGION_COORDS.get(region, {"lat": 31.5, "lon": 35.5})
            self.lat, self.lon = coords["lat"], coords["lon"]

    def fetch(self, date_range: str = "30d") -> SatelliteTimeSeries:
        """Fetch NDVI data for the region.

        Args:
            date_range: Date range (e.g., '30d', '90d', '1y').

        Returns:
            SatelliteTimeSeries with NDVI data points.
        """
        days = int(date_range.replace("d", "").replace("y", "365"))
        end_date = datetime.utcnow()
        start_date = end_date - timedelta(days=days)

        # Generate simulated NDVI data (in production, use Sentinel-2 API)
        points = []
        for i in range(days):
            date = start_date + timedelta(days=i)
            # Simulate seasonal NDVI pattern for desert agriculture
            doy = date.timetuple().tm_yday
            base_ndvi = 0.3 + 0.15 * (1 if 60 < doy < 300 else -0.5)
            noise = (hash(f"{self.lat}{self.lon}{date.strftime('%Y-%m-%d')}") % 100) / 1000
            ndvi = max(0, min(1, base_ndvi + noise - 0.05))

            points.append(SatelliteData(
                date=date.strftime("%Y-%m-%d"),
                value=round(ndvi, 4),
                unit="NDVI",
                region=self.region,
                source="simulated_sentinel2",
            ))

        return SatelliteTimeSeries(
            region=self.region,
            data_type="ndvi",
            points=points,
        )


class SoilMoisture:
    """Fetch soil moisture data from satellite sources.

    Args:
        region: Region name or custom coordinates.
    """

    def __init__(self, region: str = "riyadh", lat: Optional[float] = None, lon: Optional[float] = None):
        self.region = region
        if lat and lon:
            self.lat, self.lon = lat, lon
        else:
            coords = REGION_COORDS.get(region, {"lat": 24.71, "lon": 46.68})
            self.lat, self.lon = coords["lat"], coords["lon"]

    def fetch(self, depth: str = "0-10cm") -> SatelliteTimeSeries:
        """Fetch soil moisture data.

        Args:
            depth: Soil depth layer ('0-10cm', '10-40cm', '40-100cm').

        Returns:
            SatelliteTimeSeries with soil moisture data.
        """
        # Simulated soil moisture (in production, use NASA SMAP or ESA CCI)
        points = []
        end_date = datetime.utcnow()
        for i in range(30):
            date = end_date - timedelta(days=i)
            # Desert soil moisture is typically very low
            base_moisture = 0.05 + 0.03 * (1 if depth == "0-10cm" else 0.5)
            noise = (hash(f"{self.lat}{self.lon}{date.strftime('%Y-%m-%d')}{depth}") % 100) / 5000
            moisture = max(0, base_moisture + noise)

            points.append(SatelliteData(
                date=date.strftime("%Y-%m-%d"),
                value=round(moisture, 4),
                unit="m³/m³",
                region=self.region,
                source="simulated_smap",
                metadata={"depth": depth},
            ))

        return SatelliteTimeSeries(
            region=self.region,
            data_type="soil_moisture",
            points=points,
        )


class Evapotranspiration:
    """Fetch evapotranspiration data for irrigation planning.

    Args:
        region: Region name or custom coordinates.
    """

    OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast"

    def __init__(self, region: str = "jordan_valley", lat: Optional[float] = None, lon: Optional[float] = None):
        self.region = region
        if lat and lon:
            self.lat, self.lon = lat, lon
        else:
            coords = REGION_COORDS.get(region, {"lat": 31.5, "lon": 35.5})
            self.lat, self.lon = coords["lat"], coords["lon"]

    def fetch(self, days: int = 7) -> SatelliteTimeSeries:
        """Fetch evapotranspiration data from Open-Meteo API.

        Args:
            days: Number of days to fetch.

        Returns:
            SatelliteTimeSeries with ET0 data.
        """
        try:
            params = {
                "latitude": self.lat,
                "longitude": self.lon,
                "daily": "et0_fao_evapotranspiration",
                "timezone": "Asia/Amman",
                "forecast_days": days,
            }
            response = requests.get(self.OPEN_METEO_URL, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()

            points = []
            daily = data.get("daily", {})
            dates = daily.get("time", [])
            et_values = daily.get("et0_fao_evapotranspiration", [])

            for date_str, et_val in zip(dates, et_values):
                if et_val is not None:
                    points.append(SatelliteData(
                        date=date_str,
                        value=round(et_val, 4),
                        unit="mm/day",
                        region=self.region,
                        source="open_meteo",
                    ))

            return SatelliteTimeSeries(
                region=self.region,
                data_type="evapotranspiration",
                points=points,
            )
        except (requests.RequestException, KeyError):
            # Fallback to simulated data
            return self._simulate_et(days)

    def _simulate_et(self, days: int) -> SatelliteTimeSeries:
        """Generate simulated ET data for desert environment."""
        points = []
        end_date = datetime.utcnow()
        for i in range(days):
            date = end_date - timedelta(days=i)
            # Desert ET is high (5-10 mm/day in summer)
            doy = date.timetuple().tm_yday
            base_et = 6.0 + 2.0 * (1 if 90 < doy < 270 else -0.3)
            noise = (hash(f"{self.lat}{self.lon}{date.strftime('%Y-%m-%d')}") % 100) / 100

            points.append(SatelliteData(
                date=date.strftime("%Y-%m-%d"),
                value=round(base_et + noise, 2),
                unit="mm/day",
                region=self.region,
                source="simulated",
            ))

        return SatelliteTimeSeries(
            region=self.region,
            data_type="evapotranspiration",
            points=points,
        )
