"""Hotel business configuration."""

HOTEL_CONFIG = {
    "name": "The Grand Elm Hotel",
    "business_type": "hotel",
    "tagline": "Where comfort meets elegance",
    "phone": "555-472-6335",          # 555-GRAND-ELM
    "email": "reservations@grandelm.com",
    "address": "789 Elm Avenue, Downtown, Chicago, IL 60601",
    "star_rating": 4,
    "total_rooms": 75,
    "founded": "1998",

    "business_hours": {
        "monday":    {"open": "00:00", "close": "23:59"},
        "tuesday":   {"open": "00:00", "close": "23:59"},
        "wednesday": {"open": "00:00", "close": "23:59"},
        "thursday":  {"open": "00:00", "close": "23:59"},
        "friday":    {"open": "00:00", "close": "23:59"},
        "saturday":  {"open": "00:00", "close": "23:59"},
        "sunday":    {"open": "00:00", "close": "23:59"},
    },
    "emergency_hours": "Front desk staffed 24/7",

    "check_in_time": "15:00",
    "check_out_time": "11:00",

    # Room inventory
    "rooms": {
        "single": {
            "display_name": "Single Room",
            "description": "Cozy room with one queen bed, ideal for solo travellers.",
            "capacity": 1,
            "rate_per_night": 99,
            "count": 20,
            "amenities": ["Queen bed", "32\" TV", "Free WiFi", "Work desk", "En-suite bathroom"],
        },
        "double": {
            "display_name": "Double Room",
            "description": "Spacious room with two queen beds, perfect for couples or small families.",
            "capacity": 2,
            "rate_per_night": 139,
            "count": 30,
            "amenities": ["Two queen beds", "40\" TV", "Free WiFi", "Mini-fridge", "En-suite bathroom"],
        },
        "deluxe_double": {
            "display_name": "Deluxe Double",
            "description": "Premium room with city views, king bed, and upgraded furnishings.",
            "capacity": 2,
            "rate_per_night": 189,
            "count": 15,
            "amenities": ["King bed", "City view", "50\" Smart TV", "Free WiFi", "Mini-bar", "Soaking tub"],
        },
        "suite": {
            "display_name": "Executive Suite",
            "description": "Luxurious suite with separate living area, perfect for extended stays or special occasions.",
            "capacity": 4,
            "rate_per_night": 329,
            "count": 10,
            "amenities": ["King bed", "Separate living room", "65\" Smart TV", "Free WiFi", "Full mini-bar", "Whirlpool tub", "Butler service"],
        },
    },

    "amenities": [
        "Free High-Speed WiFi",
        "Outdoor Heated Pool (seasonal)",
        "Fitness Center (24/7)",
        "The Elm Restaurant & Bar (6am–11pm)",
        "Valet Parking ($25/night)",
        "Self-Parking ($15/night)",
        "Concierge Services",
        "Business Center",
        "Spa & Wellness Center",
        "Airport Shuttle ($30/person)",
        "Dry Cleaning / Laundry",
        "Room Service (6am–midnight)",
    ],

    "services": [
        {"name": "Room Booking",          "duration_minutes": 0, "price_estimate": "From $99/night"},
        {"name": "Airport Shuttle",       "duration_minutes": 0, "price_estimate": "$30/person"},
        {"name": "Spa Appointment",       "duration_minutes": 0, "price_estimate": "From $80/session"},
        {"name": "Restaurant Reservation","duration_minutes": 0, "price_estimate": "Complimentary"},
        {"name": "Tour Booking",          "duration_minutes": 0, "price_estimate": "Varies"},
        {"name": "Late Checkout",         "duration_minutes": 0, "price_estimate": "$30 if available"},
        {"name": "Early Check-in",        "duration_minutes": 0, "price_estimate": "$30 if available"},
    ],

    "policies": {
        "cancellation": "Free cancellation up to 48 hours before check-in. Within 48 hours: 1-night charge.",
        "pets": "Pet-friendly — $35/night pet fee. Max 2 pets under 50 lbs.",
        "smoking": "100% smoke-free property. $250 cleaning fee for violations.",
        "children": "Children 12 and under stay free (existing bedding).",
        "extra_bed": "Rollaway bed available for $25/night — subject to room type.",
        "parking": "Valet $25/night or self-park $15/night.",
        "check_in_id": "Valid government-issued photo ID and credit card required at check-in.",
        "age_requirement": "Guests must be 21+ to check in without a co-signer.",
    },

    "payment_methods": ["All major credit cards", "Debit cards", "Cash (with $200 deposit)", "Corporate billing accounts"],

    "loyalty_program": "Grand Elm Rewards — earn 10 points per $1, redeem for free nights and upgrades.",

    "emergency_services": [
        "Medical emergency — dial 911 then front desk",
        "Fire alarm",
        "Security concern",
        "Maintenance emergency (flood, power, etc.)",
    ],

    "agent_notes": [
        "Always confirm the guest's full name, phone, email, and number of guests before booking.",
        "Mention free cancellation within 48 hours — it's a key selling point.",
        "Proactively mention pet policy and parking options.",
        "For special occasions (anniversaries, birthdays), offer to arrange flowers/champagne via concierge.",
        "Mention the loyalty program for returning guests or those booking multiple nights.",
        "For groups of 5+ rooms, transfer to the group sales team at groups@grandelm.com.",
        "Suite upgrades are often available at check-in — mention this to callers who want 'something special'.",
    ],
}
