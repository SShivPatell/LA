"""
Tool definitions for the Reception Agent.

Two parts:
  1. TOOL_SCHEMAS  — Anthropic tool-use schema list sent to the API.
  2. ToolsHandler  — Executes tool calls and returns JSON-serialisable results.
"""
import json
import os
from datetime import datetime, date as date_type
from typing import Any

from .booking import BookingManager

# ── Anthropic tool schemas ─────────────────────────────────────────────────

TOOL_SCHEMAS = [
    {
        "name": "check_availability",
        "description": (
            "Check whether a specific date/time slot is available for booking. "
            "Use this before attempting to create a booking."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "date": {
                    "type": "string",
                    "description": "Date in YYYY-MM-DD format.",
                },
                "time": {
                    "type": "string",
                    "description": "Time in HH:MM (24-hour) format.",
                },
                "service_type": {
                    "type": "string",
                    "description": "Type of service or room type being requested.",
                },
                "duration_minutes": {
                    "type": "integer",
                    "description": "Expected duration in minutes. Defaults to 120.",
                },
            },
            "required": ["date", "time"],
        },
    },
    {
        "name": "get_available_slots",
        "description": (
            "Get all available appointment time slots for a given date. "
            "Useful when the caller is flexible about the exact time."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "date": {
                    "type": "string",
                    "description": "Date in YYYY-MM-DD format.",
                },
                "service_type": {
                    "type": "string",
                    "description": "Type of service (used to determine slot duration).",
                },
            },
            "required": ["date"],
        },
    },
    {
        "name": "create_booking",
        "description": (
            "Create a confirmed booking or reservation. "
            "For service businesses (HVAC, roofing): requires date and time. "
            "For hotels: requires check_in_date, check_out_date, and room_type."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "customer_name": {"type": "string"},
                "customer_phone": {"type": "string"},
                "customer_email": {"type": "string"},
                "service_type": {
                    "type": "string",
                    "description": "Service being booked (e.g. 'AC Repair', 'Roof Inspection', 'Room Booking').",
                },
                # Service-booking fields
                "date": {
                    "type": "string",
                    "description": "Appointment date YYYY-MM-DD (service businesses).",
                },
                "time": {
                    "type": "string",
                    "description": "Appointment time HH:MM 24h (service businesses).",
                },
                "duration_minutes": {
                    "type": "integer",
                    "description": "Expected job duration in minutes.",
                },
                # Hotel-specific fields
                "room_type": {
                    "type": "string",
                    "description": "Hotel room type (single, double, deluxe_double, suite).",
                },
                "check_in_date": {
                    "type": "string",
                    "description": "Hotel check-in date YYYY-MM-DD.",
                },
                "check_out_date": {
                    "type": "string",
                    "description": "Hotel check-out date YYYY-MM-DD.",
                },
                "num_guests": {
                    "type": "integer",
                    "description": "Number of guests for hotel booking.",
                },
                # Shared
                "address": {
                    "type": "string",
                    "description": "Service address (for HVAC/roofing).",
                },
                "notes": {
                    "type": "string",
                    "description": "Any special instructions or notes from the caller.",
                },
            },
            "required": ["customer_name", "customer_phone", "service_type"],
        },
    },
    {
        "name": "get_booking",
        "description": "Look up existing bookings by booking ID or customer phone number.",
        "input_schema": {
            "type": "object",
            "properties": {
                "booking_id": {
                    "type": "string",
                    "description": "The booking confirmation ID.",
                },
                "customer_phone": {
                    "type": "string",
                    "description": "Customer phone number to search by.",
                },
                "date": {
                    "type": "string",
                    "description": "Filter bookings on a specific date YYYY-MM-DD.",
                },
            },
        },
    },
    {
        "name": "cancel_booking",
        "description": "Cancel an existing booking or reservation.",
        "input_schema": {
            "type": "object",
            "properties": {
                "booking_id": {
                    "type": "string",
                    "description": "The booking ID to cancel.",
                },
            },
            "required": ["booking_id"],
        },
    },
    {
        "name": "modify_booking",
        "description": "Reschedule or modify an existing booking.",
        "input_schema": {
            "type": "object",
            "properties": {
                "booking_id": {"type": "string"},
                "new_date": {
                    "type": "string",
                    "description": "New appointment date YYYY-MM-DD.",
                },
                "new_time": {
                    "type": "string",
                    "description": "New appointment time HH:MM.",
                },
                "new_check_in": {
                    "type": "string",
                    "description": "New hotel check-in date YYYY-MM-DD.",
                },
                "new_check_out": {
                    "type": "string",
                    "description": "New hotel check-out date YYYY-MM-DD.",
                },
            },
            "required": ["booking_id"],
        },
    },
    {
        "name": "get_business_info",
        "description": (
            "Retrieve business information such as hours, services, pricing, "
            "location, emergency contact, or all details."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "info_type": {
                    "type": "string",
                    "enum": ["hours", "services", "pricing", "location", "emergency", "policies", "all"],
                    "description": "Category of information to retrieve.",
                },
            },
            "required": ["info_type"],
        },
    },
    {
        "name": "flag_emergency",
        "description": (
            "Flag this call as an emergency requiring immediate technician dispatch or escalation. "
            "Use for: no heat/AC in extreme weather, active leaks, gas smell, structural damage, "
            "any situation that poses safety risk."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "customer_name": {"type": "string"},
                "customer_phone": {"type": "string"},
                "customer_address": {"type": "string"},
                "issue_description": {
                    "type": "string",
                    "description": "Detailed description of the emergency situation.",
                },
                "priority": {
                    "type": "string",
                    "enum": ["high", "critical"],
                    "description": "high = urgent but safe, critical = immediate safety risk.",
                },
            },
            "required": ["issue_description", "priority"],
        },
    },
]

# ── Tool executor ─────────────────────────────────────────────────────────

class ToolsHandler:
    """Executes tool calls from the agent and returns structured results."""

    def __init__(self, booking_manager: BookingManager, business_config: dict):
        self.bm = booking_manager
        self.config = business_config

    def execute(self, tool_name: str, tool_input: dict) -> dict:
        handlers = {
            "check_availability": self._check_availability,
            "get_available_slots": self._get_available_slots,
            "create_booking": self._create_booking,
            "get_booking": self._get_booking,
            "cancel_booking": self._cancel_booking,
            "modify_booking": self._modify_booking,
            "get_business_info": self._get_business_info,
            "flag_emergency": self._flag_emergency,
        }
        handler = handlers.get(tool_name)
        if not handler:
            return {"error": f"Unknown tool: {tool_name}"}
        try:
            return handler(**tool_input)
        except Exception as e:
            return {"error": str(e)}

    # ── Individual handlers ───────────────────────────────────────────────

    def _check_availability(
        self,
        date: str,
        time: str,
        service_type: str = "",
        duration_minutes: int = 120,
    ) -> dict:
        # Validate date is not in the past
        try:
            req_date = datetime.strptime(date, "%Y-%m-%d").date()
        except ValueError:
            return {"available": False, "reason": "Invalid date format. Use YYYY-MM-DD."}

        if req_date < date_type.today():
            return {"available": False, "reason": "Cannot book appointments in the past."}

        # For hotels, use a different check
        if self.config.get("business_type") == "hotel":
            return {
                "available": True,
                "note": "For hotel bookings please provide check-in and check-out dates.",
            }

        # Determine duration from service config if not provided
        if duration_minutes == 120:
            duration_minutes = self._service_duration(service_type)

        available = self.bm.is_slot_available(date, time, duration_minutes)
        if available:
            return {
                "available": True,
                "date": date,
                "time": time,
                "duration_minutes": duration_minutes,
            }
        else:
            # Suggest nearby slots
            hours = self.config.get("business_hours", {})
            start = hours.get("open", "08:00")
            end = hours.get("close", "17:00")
            alternatives = self.bm.get_available_slots(
                date, start, end, duration_minutes
            )
            return {
                "available": False,
                "reason": f"The {time} slot on {date} is already booked.",
                "alternative_slots": alternatives[:4],
            }

    def _get_available_slots(self, date: str, service_type: str = "") -> dict:
        try:
            req_date = datetime.strptime(date, "%Y-%m-%d").date()
        except ValueError:
            return {"error": "Invalid date format. Use YYYY-MM-DD."}

        if req_date < date_type.today():
            return {"error": "Cannot check availability for past dates."}

        # Check if business is open that day
        day_name = req_date.strftime("%A").lower()
        hours = self.config.get("business_hours", {})
        day_hours = hours.get(day_name, {})
        if not day_hours or day_hours.get("closed"):
            return {
                "available_slots": [],
                "message": f"The business is closed on {day_name.capitalize()}s.",
            }

        open_time = day_hours.get("open", hours.get("open", "08:00"))
        close_time = day_hours.get("close", hours.get("close", "17:00"))
        duration = self._service_duration(service_type)

        # Use configured time slots if available
        configured_slots = self.config.get("time_slots")
        slots = self.bm.get_available_slots(
            date, open_time, close_time, duration, configured_slots
        )
        return {
            "date": date,
            "available_slots": slots,
            "duration_minutes": duration,
            "service_type": service_type or "General",
        }

    def _create_booking(self, **kwargs) -> dict:
        business_type = self.config.get("business_type")

        # Pre-flight checks for service businesses
        if business_type in ("hvac", "roofing"):
            date = kwargs.get("date")
            time = kwargs.get("time")
            if not date or not time:
                return {"success": False, "error": "Date and time are required for service bookings."}

            duration = kwargs.get("duration_minutes") or self._service_duration(
                kwargs.get("service_type", "")
            )
            kwargs["duration_minutes"] = duration

            if not self.bm.is_slot_available(date, time, duration):
                return {
                    "success": False,
                    "error": f"The {time} slot on {date} is no longer available. Please check availability first.",
                }

        elif business_type == "hotel":
            check_in = kwargs.get("check_in_date")
            check_out = kwargs.get("check_out_date")
            room_type = kwargs.get("room_type", "double")
            if not check_in or not check_out:
                return {"success": False, "error": "Check-in and check-out dates are required for hotel bookings."}

            rooms = self.config.get("rooms", {})
            room_info = rooms.get(room_type)
            if not room_info:
                return {"success": False, "error": f"Unknown room type '{room_type}'."}

            booked = self.bm.count_hotel_bookings(room_type, check_in, check_out)
            capacity = room_info.get("count", 1)
            if booked >= capacity:
                return {
                    "success": False,
                    "error": f"No {room_type} rooms available for those dates.",
                }
            # Calculate price
            try:
                nights = (
                    datetime.strptime(check_out, "%Y-%m-%d")
                    - datetime.strptime(check_in, "%Y-%m-%d")
                ).days
                rate = room_info.get("rate_per_night", 0)
                kwargs["total_price"] = nights * rate
                kwargs["nights"] = nights
            except ValueError:
                pass

        kwargs["business_type"] = business_type
        booking = self.bm.create_booking(**kwargs)
        return {
            "success": True,
            "booking_id": booking["id"],
            "booking": booking,
            "message": f"Booking confirmed! Confirmation ID: {booking['id']}",
        }

    def _get_booking(
        self,
        booking_id: str = None,
        customer_phone: str = None,
        date: str = None,
    ) -> dict:
        results = self.bm.get_bookings(booking_id, customer_phone, date)
        if not results:
            return {"found": False, "message": "No bookings found matching the provided details."}
        return {"found": True, "count": len(results), "bookings": results}

    def _cancel_booking(self, booking_id: str) -> dict:
        booking = self.bm.cancel_booking(booking_id)
        if booking:
            return {
                "success": True,
                "message": f"Booking {booking_id} has been cancelled.",
                "booking": booking,
            }
        return {"success": False, "error": f"No booking found with ID {booking_id}."}

    def _modify_booking(
        self,
        booking_id: str,
        new_date: str = None,
        new_time: str = None,
        new_check_in: str = None,
        new_check_out: str = None,
    ) -> dict:
        # Validate new slot availability if rescheduling a service appointment
        if new_date and new_time:
            bookings = self.bm.get_bookings(booking_id=booking_id)
            if bookings:
                duration = bookings[0].get("duration_minutes", 120)
                if not self.bm.is_slot_available(new_date, new_time, duration):
                    return {
                        "success": False,
                        "error": f"The new slot {new_time} on {new_date} is not available.",
                    }

        booking = self.bm.modify_booking(booking_id, new_date, new_time, new_check_in, new_check_out)
        if booking:
            return {
                "success": True,
                "message": f"Booking {booking_id} has been updated.",
                "booking": booking,
            }
        return {"success": False, "error": f"No booking found with ID {booking_id}."}

    def _get_business_info(self, info_type: str) -> dict:
        cfg = self.config
        info: dict[str, Any] = {}

        if info_type in ("hours", "all"):
            info["hours"] = cfg.get("business_hours", {})
            info["emergency_hours"] = cfg.get("emergency_hours", "N/A")

        if info_type in ("services", "all"):
            info["services"] = cfg.get("services", [])

        if info_type in ("pricing", "all"):
            services = cfg.get("services", [])
            info["pricing"] = [
                {"service": s["name"], "price": s.get("price_estimate", "Call for quote")}
                for s in services
            ]

        if info_type in ("location", "all"):
            info["name"] = cfg.get("name", "")
            info["address"] = cfg.get("address", "")
            info["phone"] = cfg.get("phone", "")
            info["email"] = cfg.get("email", "")
            info["service_area"] = cfg.get("service_area", "")

        if info_type in ("emergency", "all"):
            info["emergency_contact"] = cfg.get("emergency_phone", cfg.get("phone", ""))
            info["emergency_hours"] = cfg.get("emergency_hours", "During business hours only")
            info["emergency_services"] = cfg.get("emergency_services", [])

        if info_type in ("policies", "all"):
            info["policies"] = cfg.get("policies", {})
            info["payment_methods"] = cfg.get("payment_methods", [])
            info["warranty"] = cfg.get("warranty", "")

        if info_type == "all":
            info["business_type"] = cfg.get("business_type", "")
            info["rooms"] = cfg.get("rooms", {})  # Hotel-specific

        return info

    def _flag_emergency(
        self,
        issue_description: str,
        priority: str,
        customer_name: str = "Unknown",
        customer_phone: str = "Unknown",
        customer_address: str = "Unknown",
    ) -> dict:
        timestamp = datetime.now().isoformat(timespec="seconds")
        emergency = {
            "type": "EMERGENCY",
            "priority": priority.upper(),
            "timestamp": timestamp,
            "customer_name": customer_name,
            "customer_phone": customer_phone,
            "customer_address": customer_address,
            "issue": issue_description,
            "business_type": self.config.get("business_type", ""),
        }

        # Persist to a separate emergency log
        log_path = "data/emergencies.json"
        os.makedirs("data", exist_ok=True)
        if os.path.exists(log_path):
            with open(log_path) as f:
                log = json.load(f)
        else:
            log = []
        log.append(emergency)
        with open(log_path, "w") as f:
            json.dump(log, f, indent=2)

        emergency_phone = self.config.get("emergency_phone", self.config.get("phone", ""))
        return {
            "flagged": True,
            "priority": priority.upper(),
            "message": (
                f"Emergency flagged at {timestamp}. "
                f"An on-call technician/manager has been alerted. "
                f"Emergency line: {emergency_phone}"
            ),
            "emergency_record": emergency,
        }

    # ── Helpers ───────────────────────────────────────────────────────────

    def _service_duration(self, service_type: str) -> int:
        """Return duration_minutes for a given service type from config."""
        for svc in self.config.get("services", []):
            if svc["name"].lower() == service_type.lower():
                return svc.get("duration_minutes", 120)
        return self.config.get("default_slot_duration", 120)


