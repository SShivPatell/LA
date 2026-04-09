"""
Built-in business type configurations.
Each config is a plain dict consumed by ReceptionAgent and ToolsHandler.
"""
from .hvac import HVAC_CONFIG
from .roofing import ROOFING_CONFIG
from .hotel import HOTEL_CONFIG

BUSINESS_CONFIGS = {
    "hvac": HVAC_CONFIG,
    "roofing": ROOFING_CONFIG,
    "hotel": HOTEL_CONFIG,
}

__all__ = ["BUSINESS_CONFIGS", "HVAC_CONFIG", "ROOFING_CONFIG", "HOTEL_CONFIG"]
