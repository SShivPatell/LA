"""HVAC business configuration."""

HVAC_CONFIG = {
    "name": "CoolBreeze HVAC Services",
    "business_type": "hvac",
    "tagline": "Keeping you comfortable year-round",
    "phone": "555-265-2247",          # 555-COOL-AIR
    "emergency_phone": "555-265-2247",
    "email": "service@coolbreezeehvac.com",
    "address": "123 Comfort Lane, Springfield, IL 62701",
    "service_area": "Springfield and surrounding areas within 30 miles",
    "technician_count": 5,
    "founded": "2005",

    # Business hours per weekday
    "business_hours": {
        "monday":    {"open": "08:00", "close": "18:00"},
        "tuesday":   {"open": "08:00", "close": "18:00"},
        "wednesday": {"open": "08:00", "close": "18:00"},
        "thursday":  {"open": "08:00", "close": "18:00"},
        "friday":    {"open": "08:00", "close": "18:00"},
        "saturday":  {"open": "09:00", "close": "15:00"},
        "sunday":    {"closed": True},
    },
    "emergency_hours": "24/7 for emergencies",

    # Appointment time slots offered during business hours
    "time_slots": ["08:00", "10:00", "12:00", "14:00", "16:00"],
    "default_slot_duration": 120,

    "services": [
        {"name": "Diagnostic Visit",        "duration_minutes": 60,  "price_estimate": "$89"},
        {"name": "AC Repair",               "duration_minutes": 120, "price_estimate": "$150–$500"},
        {"name": "AC Installation",         "duration_minutes": 300, "price_estimate": "$2,500–$5,500"},
        {"name": "Heating Repair",          "duration_minutes": 120, "price_estimate": "$150–$500"},
        {"name": "Heating Installation",    "duration_minutes": 300, "price_estimate": "$2,000–$4,500"},
        {"name": "HVAC Maintenance",        "duration_minutes": 90,  "price_estimate": "$89–$150"},
        {"name": "Duct Cleaning",           "duration_minutes": 180, "price_estimate": "$300–$600"},
        {"name": "Air Quality Check",       "duration_minutes": 60,  "price_estimate": "$89"},
        {"name": "Thermostat Installation", "duration_minutes": 60,  "price_estimate": "$150–$350"},
        {"name": "Refrigerant Recharge",    "duration_minutes": 90,  "price_estimate": "$150–$400"},
    ],

    # Situations that trigger emergency flag
    "emergency_services": [
        "No heat in freezing weather",
        "No AC in extreme heat (especially for elderly/infants)",
        "Gas smell or suspected gas leak",
        "Refrigerant leak",
        "System sparking or burning smell",
        "Carbon monoxide alarm triggered",
    ],

    "brands_serviced": ["Carrier", "Lennox", "Trane", "Goodman", "Rheem", "York", "Bryant", "Daikin"],

    "payment_methods": ["Cash", "Visa/Mastercard", "American Express", "Check", "Financing available (12 months 0%)"],
    "warranty": "1-year labor warranty; manufacturer warranty on all parts and equipment",

    "policies": {
        "diagnostic_fee": "$89 — waived if repair is booked same visit",
        "cancellation": "Please cancel at least 24 hours in advance",
        "service_guarantee": "100% satisfaction guaranteed or we return at no charge",
        "estimate": "Free written estimates for installations",
    },

    # System-prompt extras for the agent
    "agent_notes": [
        "Always ask for the service address (may differ from billing address).",
        "Ask about system brand and approximate age (if known) for repair calls.",
        "Mention the $89 diagnostic fee is waived if repair is booked same day.",
        "For installations, a free in-home estimate is available — no commitment required.",
        "Offer our maintenance plan ($149/year) when appropriate — covers two tune-ups and priority scheduling.",
        "Technician calls 30 minutes before arrival.",
    ],
}
