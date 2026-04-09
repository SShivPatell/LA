"""Roofing business configuration."""

ROOFING_CONFIG = {
    "name": "SkyShield Roofing Co.",
    "business_type": "roofing",
    "tagline": "Protecting your home from the top down",
    "phone": "555-766-3349",          # 555-ROOF-FIX
    "emergency_phone": "555-766-3349",
    "email": "info@skyshieldroofing.com",
    "address": "456 Shingle Blvd, Riverdale, IL 60827",
    "service_area": "Riverdale, Chicago metro, and Cook County",
    "crew_count": 8,
    "founded": "2010",
    "license": "IL Roofing Contractor #RC-20108",
    "insurance": "Fully insured — $2M liability",

    "business_hours": {
        "monday":    {"open": "07:00", "close": "17:00"},
        "tuesday":   {"open": "07:00", "close": "17:00"},
        "wednesday": {"open": "07:00", "close": "17:00"},
        "thursday":  {"open": "07:00", "close": "17:00"},
        "friday":    {"open": "07:00", "close": "17:00"},
        "saturday":  {"open": "08:00", "close": "14:00"},
        "sunday":    {"closed": True},
    },
    "emergency_hours": "Emergency tarping available 24/7 after severe storms",

    "time_slots": ["07:00", "09:00", "11:00", "13:00"],
    "default_slot_duration": 120,

    "services": [
        {"name": "Free Roof Inspection",     "duration_minutes": 60,  "price_estimate": "Free"},
        {"name": "Storm Damage Assessment",  "duration_minutes": 90,  "price_estimate": "Free"},
        {"name": "Roof Repair",              "duration_minutes": 180, "price_estimate": "$300–$1,500"},
        {"name": "Roof Replacement",         "duration_minutes": 480, "price_estimate": "$8,000–$25,000"},
        {"name": "Flat Roof Installation",   "duration_minutes": 480, "price_estimate": "$6,000–$18,000"},
        {"name": "Gutter Cleaning",          "duration_minutes": 120, "price_estimate": "$150–$350"},
        {"name": "Gutter Installation",      "duration_minutes": 240, "price_estimate": "$1,000–$3,000"},
        {"name": "Gutter Guard Installation","duration_minutes": 180, "price_estimate": "$600–$2,000"},
        {"name": "Skylight Installation",    "duration_minutes": 240, "price_estimate": "$1,500–$4,000"},
        {"name": "Emergency Tarping",        "duration_minutes": 60,  "price_estimate": "$250–$600"},
        {"name": "Chimney Flashing Repair",  "duration_minutes": 120, "price_estimate": "$300–$800"},
    ],

    "emergency_services": [
        "Active roof leak during rain",
        "Storm damage — missing shingles or sections",
        "Tree branch puncture",
        "Structural sagging after storm",
        "Severe hail damage",
    ],

    "roofing_materials": ["Asphalt Shingles", "Metal Roofing", "TPO/EPDM (Flat)", "Wood Shake", "Tile"],

    "payment_methods": ["Cash", "Check", "Credit Card", "Insurance claim assistance", "Financing available"],
    "warranty": "10-year workmanship warranty; manufacturer material warranty up to 50 years",

    "policies": {
        "inspection": "Free no-obligation inspection and written estimate",
        "insurance_claims": "We work directly with your insurance company",
        "cancellation": "24-hour notice appreciated for appointments",
        "payment": "50% deposit on replacements; balance on completion",
        "safety": "All crews use fall-protection equipment — OSHA compliant",
    },

    "agent_notes": [
        "Always ask for the property address and roof type (shingles, flat, tile, etc.).",
        "If they mention a storm, mention we do FREE storm damage assessments and work with insurance.",
        "For active leaks or visible structural damage, offer emergency tarping — available same day.",
        "Roof replacements require an in-person free estimate — no commitment needed.",
        "Mention the 10-year workmanship warranty as a key differentiator.",
        "Insurance claim assistance is a major value-add — bring this up for storm damage calls.",
    ],
}
