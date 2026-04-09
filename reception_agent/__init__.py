"""
Reception Agent — AI-powered phone reception for small businesses.

Supports HVAC, roofing, and hotel business types out of the box.
Extensible via custom business config dicts or JSON files.
"""
from .agent import ReceptionAgent
from .booking import BookingManager
from .business_types import BUSINESS_CONFIGS

__all__ = ["ReceptionAgent", "BookingManager", "BUSINESS_CONFIGS"]
__version__ = "1.0.0"
