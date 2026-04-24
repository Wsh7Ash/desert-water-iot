"""Hydroponics optimization for desert environments."""

from dataclasses import dataclass, field
from typing import Dict, List, Optional


# Crop-specific optimal ranges
CROP_PROFILES = {
    "lettuce": {
        "ph_range": (5.5, 6.5),
        "ec_range": (0.8, 1.2),
        "temp_range": (15.0, 25.0),
        "light_hours": 12,
        "water_temp_range": (18.0, 24.0),
        "nutrient_solution": "leafy_green",
    },
    "tomato": {
        "ph_range": (5.5, 6.5),
        "ec_range": (2.0, 5.0),
        "temp_range": (18.0, 30.0),
        "light_hours": 14,
        "water_temp_range": (20.0, 26.0),
        "nutrient_solution": "fruiting",
    },
    "cucumber": {
        "ph_range": (5.5, 6.0),
        "ec_range": (1.7, 2.5),
        "temp_range": (20.0, 30.0),
        "light_hours": 14,
        "water_temp_range": (20.0, 25.0),
        "nutrient_solution": "fruiting",
    },
    "basil": {
        "ph_range": (5.5, 6.5),
        "ec_range": (1.0, 1.6),
        "temp_range": (18.0, 28.0),
        "light_hours": 12,
        "water_temp_range": (18.0, 24.0),
        "nutrient_solution": "herb",
    },
    "strawberry": {
        "ph_range": (5.5, 6.5),
        "ec_range": (1.0, 1.5),
        "temp_range": (15.0, 25.0),
        "light_hours": 12,
        "water_temp_range": (18.0, 22.0),
        "nutrient_solution": "fruiting",
    },
    "pepper": {
        "ph_range": (5.5, 6.5),
        "ec_range": (2.0, 3.5),
        "temp_range": (20.0, 30.0),
        "light_hours": 14,
        "water_temp_range": (20.0, 26.0),
        "nutrient_solution": "fruiting",
    },
}

# Nutrient solution recipes (mL per 10L water)
NUTRIENT_RECIPES = {
    "leafy_green": {
        "flora_gro": 5.0,
        "flora_micro": 5.0,
        "flora_bloom": 2.5,
        "calmag": 2.5,
    },
    "fruiting": {
        "flora_gro": 5.0,
        "flora_micro": 5.0,
        "flora_bloom": 10.0,
        "calmag": 2.5,
    },
    "herb": {
        "flora_gro": 5.0,
        "flora_micro": 5.0,
        "flora_bloom": 5.0,
        "calmag": 2.5,
    },
}


@dataclass
class HydroponicsRecommendation:
    """Optimization recommendations for a hydroponics system."""

    ph_adjustment: float = 0.0
    ec_adjustment: float = 0.0
    irrigation_minutes: int = 0
    nutrient_dose_ml: Dict[str, float] = field(default_factory=dict)
    alerts: List[str] = field(default_factory=list)
    water_saving_estimate: float = 0.0  # liters saved per day
    status: str = "ok"  # ok, warning, critical


class HydroponicsOptimizer:
    """Optimize hydroponics systems for desert environments.

    Provides crop-specific recommendations for pH, EC, temperature,
    and nutrient dosing to maximize yield while minimizing water usage.

    Args:
        crop: Target crop name (must be in CROP_PROFILES).
        system_type: Type of hydroponics system ('nft', 'dwc', 'ebb_flow', 'drip').
        water_capacity: Total water capacity in liters.
    """

    SYSTEM_TYPES = ["nft", "dwc", "ebb_flow", "drip"]

    def __init__(
        self,
        crop: str = "lettuce",
        system_type: str = "nft",
        water_capacity: float = 100.0,
    ):
        if crop not in CROP_PROFILES:
            raise ValueError(
                f"Unknown crop '{crop}'. Available: {list(CROP_PROFILES.keys())}"
            )
        if system_type not in self.SYSTEM_TYPES:
            raise ValueError(
                f"Unknown system type '{system_type}'. Available: {self.SYSTEM_TYPES}"
            )

        self.crop = crop
        self.system_type = system_type
        self.water_capacity = water_capacity
        self.profile = CROP_PROFILES[crop]

    def optimize(
        self,
        current_ph: float,
        current_ec: float,
        current_temp: float,
        water_level: float,
        ambient_temp: Optional[float] = None,
        humidity: Optional[float] = None,
    ) -> HydroponicsRecommendation:
        """Generate optimization recommendations.

        Args:
            current_ph: Current pH reading.
            current_ec: Current EC reading (mS/cm).
            current_temp: Current water temperature (°C).
            water_level: Current water level (%).
            ambient_temp: Ambient temperature (°C).
            humidity: Relative humidity (%).

        Returns:
            HydroponicsRecommendation with adjustment suggestions.
        """
        alerts = []
        ph_adj = 0.0
        ec_adj = 0.0
        status = "ok"

        # pH adjustment
        ph_min, ph_max = self.profile["ph_range"]
        ph_target = (ph_min + ph_max) / 2
        if current_ph < ph_min:
            ph_adj = ph_target - current_ph
            alerts.append(f"pH too low ({current_ph:.1f}). Add pH UP by {abs(ph_adj):.1f} units.")
            status = "warning"
        elif current_ph > ph_max:
            ph_adj = ph_target - current_ph
            alerts.append(f"pH too high ({current_ph:.1f}). Add pH DOWN by {abs(ph_adj):.1f} units.")
            status = "warning"

        # EC adjustment
        ec_min, ec_max = self.profile["ec_range"]
        ec_target = (ec_min + ec_max) / 2
        if current_ec < ec_min:
            ec_adj = ec_target - current_ec
            alerts.append(f"EC too low ({current_ec:.1f}). Add nutrients: +{abs(ec_adj):.1f} mS/cm.")
            status = "warning"
        elif current_ec > ec_max:
            ec_adj = ec_target - current_ec
            alerts.append(f"EC too high ({current_ec:.1f}). Add fresh water to dilute.")
            status = "warning"

        # Temperature check
        temp_min, temp_max = self.profile["temp_range"]
        if current_temp > temp_max:
            alerts.append(f"Water temp too high ({current_temp:.1f}°C). Consider chiller or shade.")
            status = "critical" if current_temp > temp_max + 5 else "warning"
        elif current_temp < temp_min:
            alerts.append(f"Water temp too low ({current_temp:.1f}°C). Consider water heater.")
            status = "warning"

        # Desert-specific: high ambient temp causes evaporation
        water_saving = 0.0
        if ambient_temp and ambient_temp > 35:
            alerts.append(
                f"High ambient temp ({ambient_temp:.1f}°C). Increase irrigation frequency."
            )
            water_saving = -2.0  # Extra water needed

        # Irrigation timing based on system type
        irrigation_minutes = self._calculate_irrigation(
            water_level, current_temp, ambient_temp
        )

        # Water level alerts
        if water_level < 20:
            alerts.append(f"Water level critical ({water_level:.0f}%). Refill immediately!")
            status = "critical"
        elif water_level < 40:
            alerts.append(f"Water level low ({water_level:.0f}%). Plan refill soon.")
            status = "warning"

        # Nutrient dosing
        recipe = NUTRIENT_RECIPES.get(self.profile["nutrient_solution"], {})
        nutrient_dose = {k: round(v * self.water_capacity / 10, 2) for k, v in recipe.items()}

        # Estimate water saving from optimized irrigation
        if irrigation_minutes < 30:
            water_saving += 1.5  # L/day saved by efficient timing

        return HydroponicsRecommendation(
            ph_adjustment=round(ph_adj, 2),
            ec_adjustment=round(ec_adj, 2),
            irrigation_minutes=irrigation_minutes,
            nutrient_dose_ml=nutrient_dose,
            alerts=alerts,
            water_saving_estimate=round(water_saving, 2),
            status=status,
        )

    def _calculate_irrigation(
        self, water_level: float, water_temp: float, ambient_temp: Optional[float]
    ) -> int:
        """Calculate irrigation duration in minutes."""
        base_minutes = {
            "nft": 15,
            "dwc": 5,  # DWC needs less active irrigation
            "ebb_flow": 20,
            "drip": 10,
        }
        minutes = base_minutes.get(self.system_type, 15)

        # Adjust for water level
        if water_level < 50:
            minutes += 5
        if water_level < 30:
            minutes += 10

        # Adjust for temperature
        if water_temp > 28:
            minutes += 5
        if ambient_temp and ambient_temp > 38:
            minutes += 5

        return min(minutes, 60)  # Cap at 60 minutes
