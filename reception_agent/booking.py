"""
Booking Manager — persistent JSON-backed storage for appointments and reservations.
Handles service bookings (HVAC, roofing) and hotel reservations uniformly.
"""
import json
import os
import uuid
from datetime import datetime, timedelta
from typing import Optional


class BookingManager:
    def __init__(self, storage_path: str = "data/bookings.json"):
        self.storage_path = storage_path
        os.makedirs(os.path.dirname(storage_path), exist_ok=True)
        self._load()

    # ── Persistence ──────────────────────────────────────────────────────────

    def _load(self):
        if os.path.exists(self.storage_path):
            with open(self.storage_path) as f:
                self.bookings = json.load(f)
        else:
            self.bookings = []

    def _save(self):
        with open(self.storage_path, "w") as f:
            json.dump(self.bookings, f, indent=2, default=str)

    # ── Availability ──────────────────────────────────────────────────────────

    def is_slot_available(self, date: str, time: str, duration_minutes: int = 120) -> bool:
        """Return True if no confirmed booking overlaps the requested slot."""
        try:
            req_start = datetime.strptime(f"{date} {time}", "%Y-%m-%d %H:%M")
        except ValueError:
            return False
        req_end = req_start + timedelta(minutes=duration_minutes)

        for b in self.bookings:
            if b.get("date") != date or b.get("status") == "cancelled":
                continue
            b_time = b.get("time")
            if not b_time:
                continue
            try:
                b_start = datetime.strptime(f"{date} {b_time}", "%Y-%m-%d %H:%M")
            except ValueError:
                continue
            b_end = b_start + timedelta(minutes=b.get("duration_minutes", 120))
            if req_start < b_end and req_end > b_start:
                return False
        return True

    def get_available_slots(
        self,
        date: str,
        business_hours_start: str = "08:00",
        business_hours_end: str = "17:00",
        slot_duration: int = 120,
        time_slots: Optional[list] = None,
    ) -> list[str]:
        """Return list of available HH:MM strings for a given date."""
        if time_slots is None:
            # Auto-generate slots within business hours
            start = datetime.strptime(business_hours_start, "%H:%M")
            end = datetime.strptime(business_hours_end, "%H:%M")
            time_slots = []
            current = start
            while current + timedelta(minutes=slot_duration) <= end:
                time_slots.append(current.strftime("%H:%M"))
                current += timedelta(minutes=slot_duration)

        return [
            t for t in time_slots
            if self.is_slot_available(date, t, slot_duration)
        ]

    # ── Hotel availability ────────────────────────────────────────────────────

    def count_hotel_bookings(self, room_type: str, check_in: str, check_out: str) -> int:
        """Count confirmed hotel bookings for a room type overlapping the date range."""
        try:
            req_in = datetime.strptime(check_in, "%Y-%m-%d")
            req_out = datetime.strptime(check_out, "%Y-%m-%d")
        except ValueError:
            return 0

        count = 0
        for b in self.bookings:
            if b.get("status") == "cancelled":
                continue
            if b.get("room_type", "").lower() != room_type.lower():
                continue
            b_in_str = b.get("check_in_date")
            b_out_str = b.get("check_out_date")
            if not b_in_str or not b_out_str:
                continue
            try:
                b_in = datetime.strptime(b_in_str, "%Y-%m-%d")
                b_out = datetime.strptime(b_out_str, "%Y-%m-%d")
            except ValueError:
                continue
            if req_in < b_out and req_out > b_in:
                count += 1
        return count

    # ── CRUD ─────────────────────────────────────────────────────────────────

    def create_booking(self, **kwargs) -> dict:
        """Create a new booking and persist it. Returns the booking record."""
        booking = {
            "id": str(uuid.uuid4())[:8].upper(),
            "status": "confirmed",
            "created_at": datetime.now().isoformat(timespec="seconds"),
            **kwargs,
        }
        self.bookings.append(booking)
        self._save()
        return booking

    def get_bookings(
        self,
        booking_id: Optional[str] = None,
        customer_phone: Optional[str] = None,
        date: Optional[str] = None,
    ) -> list[dict]:
        results = self.bookings
        if booking_id:
            results = [b for b in results if b.get("id", "").upper() == booking_id.upper()]
        if customer_phone:
            # Normalise phone for comparison
            norm = customer_phone.replace("-", "").replace(" ", "").replace("(", "").replace(")", "")
            results = [
                b for b in results
                if b.get("customer_phone", "").replace("-", "").replace(" ", "")
                .replace("(", "").replace(")", "") == norm
            ]
        if date:
            results = [
                b for b in results
                if b.get("date") == date
                or b.get("check_in_date") == date
            ]
        return results

    def cancel_booking(self, booking_id: str) -> Optional[dict]:
        for b in self.bookings:
            if b.get("id", "").upper() == booking_id.upper():
                b["status"] = "cancelled"
                b["cancelled_at"] = datetime.now().isoformat(timespec="seconds")
                self._save()
                return b
        return None

    def modify_booking(
        self,
        booking_id: str,
        new_date: Optional[str] = None,
        new_time: Optional[str] = None,
        new_check_in: Optional[str] = None,
        new_check_out: Optional[str] = None,
    ) -> Optional[dict]:
        for b in self.bookings:
            if b.get("id", "").upper() == booking_id.upper():
                if new_date:
                    b["date"] = new_date
                if new_time:
                    b["time"] = new_time
                if new_check_in:
                    b["check_in_date"] = new_check_in
                if new_check_out:
                    b["check_out_date"] = new_check_out
                b["modified_at"] = datetime.now().isoformat(timespec="seconds")
                self._save()
                return b
        return None
